"""Static checks for a competition submission.zip (harness dialect).

Usage:
  python -I harness/validate_zip.py build/submission.zip [--model <handle>]

Mirrors the adk_submission rules documented in recon/format.md (read from the
0.2.11 source by other participants; the official validator lives in the
`metric/gemma-4-developer-agent-wheelhouse` dataset and supersedes this once we
have a Kaggle token):
  * `agent.yaml` at the archive root;
  * no absolute paths, `..`, backslashes or symlinks in member names;
  * extension whitelist .yaml .yml .md .txt .py .json .safetensors;
  * size and count limits;
  * YAML parses with `!include` resolved inside the archive;
  * one base model across the tree, equal to --model;
  * tools are bare names from the closed registry, or `agent_tool:` with a
    `config_path` that exists in the zip;
  * `generate_content_config` avoids forbidden keys and keeps
    max_output_tokens <= 32768 (warns above 8192: 32k context at scoring);
  * eval_config.yaml, if present, uses only the four known keys.
"""
from __future__ import annotations

import argparse
import posixpath
import stat
import zipfile
from pathlib import PurePosixPath

import yaml  # ty: ignore[import-not-found]

MODELS = {
    "gemma-4-31b-it-qat-w4a16-ct",
    "gemma-4-12b-it-qat-w4a16-ct",
    "gemma-4-e4b-it-qat-w4a16-ct",
    "gemma-4-e2b-it-qat-w4a16-ct",
}
TOOLS = {
    "run_command", "read_file", "edit_file", "write_file", "get_status",
    "submit_patch", "get_code_neighbors", "search_similar_code",
    "get_code_subgraph",
}
EXTS = {".yaml", ".yml", ".md", ".txt", ".py", ".json", ".safetensors"}
INCLUDE_EXTS = {".yaml", ".yml", ".md", ".txt"}
AGENT_CLASSES = {"LlmAgent", "SequentialAgent", "ParallelAgent", "LoopAgent"}
GCC_FORBIDDEN = {"tools", "system_instruction", "safety_settings", "response_schema", "http_options"}
EVAL_KEYS = {"timeout_seconds", "max_tool_calls", "max_time_minutes", "max_turns"}
MAX_UNZIPPED = 3 * 1024**3
MAX_FILES = 10_000
MAX_YAML = 1_000
MAX_OUTPUT_TOKENS = 8192
MAX_INCLUDE_DEPTH = 10


class Fail(Exception):
    pass


class _Include:
    def __init__(self, path: str):
        self.path = path


def _include_ctor(loader, node):
    return _Include(loader.construct_scalar(node))


class _Loader(yaml.SafeLoader):
    pass


_Loader.add_constructor("!include", _include_ctor)


def _norm(base: str, rel: str) -> str:
    p = posixpath.normpath(posixpath.join(posixpath.dirname(base), rel))
    if p.startswith("../") or p == ".." or posixpath.isabs(rel):
        raise Fail(f"{base}: reference escapes archive: {rel!r}")
    return p


class Checker:
    def __init__(self, zf: zipfile.ZipFile, model: str | None):
        self.zf = zf
        self.model = model
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.names: set[str] = set()
        self.models: set[str] = set()
        self.seen: set[str] = set()

    def members(self) -> None:
        total = yamls = 0
        for info in self.zf.infolist():
            name = info.filename
            p = PurePosixPath(name)
            if p.is_absolute() or ".." in p.parts or "\\" in name:
                raise Fail(f"path escape: {name!r}")
            mode = info.external_attr >> 16
            if mode and stat.S_ISLNK(mode):
                raise Fail(f"symlink: {name!r}")
            if info.is_dir():
                continue
            if p.suffix not in EXTS:
                self.errors.append(f"extension not allowed: {name!r}")
            if p.suffix in (".yaml", ".yml"):
                yamls += 1
            total += info.file_size
            self.names.add(str(p))
        if total > MAX_UNZIPPED:
            self.errors.append(f"unzipped size {total} > 3 GiB")
        if len(self.names) > MAX_FILES:
            self.errors.append(f"{len(self.names)} files > {MAX_FILES}")
        if yamls > MAX_YAML:
            self.errors.append(f"{yamls} YAML files > {MAX_YAML}")

    def load(self, path: str, depth: int = 0):
        if path not in self.names:
            raise Fail(f"missing file: {path}")
        if depth > MAX_INCLUDE_DEPTH:
            raise Fail(f"!include depth > {MAX_INCLUDE_DEPTH} at {path}")
        text = self.zf.read(path).decode("utf-8")
        if PurePosixPath(path).suffix not in (".yaml", ".yml"):
            return text
        return self._resolve(yaml.load(text, Loader=_Loader), path, depth)

    def _resolve(self, node, path, depth):
        if isinstance(node, _Include):
            target = _norm(path, node.path)
            if PurePosixPath(target).suffix not in INCLUDE_EXTS:
                raise Fail(f"{path}: !include of {target!r} not allowed")
            return self.load(target, depth + 1)
        if isinstance(node, dict):
            return {k: self._resolve(v, path, depth) for k, v in node.items()}
        if isinstance(node, list):
            return [self._resolve(v, path, depth) for v in node]
        return node

    def agent(self, path: str) -> None:  # noqa: C901
        if path in self.seen:
            return
        self.seen.add(path)
        try:
            cfg = self.load(path)
        except (Fail, yaml.YAMLError) as e:
            self.errors.append(str(e))
            return
        if not isinstance(cfg, dict):
            self.errors.append(f"{path}: not a mapping")
            return
        cls = cfg.get("agent_class", "LlmAgent")
        if cls not in AGENT_CLASSES:
            self.errors.append(f"{path}: agent_class {cls!r} not allowed")
        if not cfg.get("name"):
            self.errors.append(f"{path}: missing name")
        if cls == "LlmAgent":
            if not cfg.get("instruction"):
                self.errors.append(f"{path}: LlmAgent needs instruction")
            if "model" in cfg:
                self.models.add(str(cfg["model"]).split("/")[-1])
        if "adapter" in cfg:
            a = f"adapters/{cfg['adapter']}"
            for f in ("adapter_config.json", "adapter_model.safetensors"):
                if f"{a}/{f}" not in self.names:
                    self.errors.append(f"{path}: adapter file missing: {a}/{f}")
        gcc = cfg.get("generate_content_config") or {}
        if isinstance(gcc, dict):
            bad = GCC_FORBIDDEN & gcc.keys()
            if bad:
                self.errors.append(f"{path}: generate_content_config forbids {sorted(bad)}")
            mot = gcc.get("max_output_tokens")
            if mot is not None and not 1 <= int(mot) <= 32768:
                self.errors.append(f"{path}: max_output_tokens {mot} outside 1..32768")
            elif mot is not None and int(mot) > MAX_OUTPUT_TOKENS:
                self.warnings.append(f"{path}: max_output_tokens {mot} > {MAX_OUTPUT_TOKENS} risks 32k context overflow")  # noqa: E501
            tb = (gcc.get("thinking_config") or {}).get("thinking_budget")
            if tb is not None and not 1 <= int(tb) <= 32768:
                self.errors.append(f"{path}: thinking_budget {tb} outside 1..32768")
        for tool in cfg.get("tools") or []:
            if isinstance(tool, str):
                if tool not in TOOLS:
                    self.errors.append(f"{path}: unknown tool {tool!r}")
            elif isinstance(tool, dict) and set(tool) == {"agent_tool"}:
                cp = (tool["agent_tool"] or {}).get("config_path")
                if not cp:
                    self.errors.append(f"{path}: agent_tool without config_path")
                else:
                    self._sub(path, cp)
            else:
                self.errors.append(f"{path}: unsupported tool entry {tool!r}")
        for ref in cfg.get("sub_agents") or []:
            cp = ref.get("config_path") if isinstance(ref, dict) else None
            if not cp:
                self.errors.append(f"{path}: sub_agent without config_path")
            else:
                self._sub(path, cp)

    def _sub(self, path: str, cp: str) -> None:
        try:
            self.agent(_norm(path, cp))
        except Fail as e:
            self.errors.append(str(e))

    def eval_config(self) -> None:
        if "eval_config.yaml" not in self.names:
            return
        cfg = self.load("eval_config.yaml")
        ev = (cfg or {}).get("evaluation") if isinstance(cfg, dict) else None
        if not isinstance(ev, dict):
            self.errors.append("eval_config.yaml: missing evaluation: mapping")
            return
        bad = ev.keys() - EVAL_KEYS
        if bad:
            self.errors.append(f"eval_config.yaml: unknown keys {sorted(bad)}")
        if "timeout_seconds" not in ev and "max_time_minutes" not in ev:
            self.errors.append("eval_config.yaml: no per-task time limit; 12 h overrun voids the run")

    def run(self) -> list[str]:
        self.members()
        if "agent.yaml" not in self.names:
            raise Fail("no agent.yaml at archive root")
        self.agent("agent.yaml")
        self.eval_config()
        if len(self.models) != 1:
            self.errors.append(f"expected exactly one base model, found {sorted(self.models)}")
        for m in self.models:
            if m not in MODELS:
                self.errors.append(f"model {m!r} not in the allowed set")
            if self.model and m != self.model:
                self.errors.append(f"model {m!r} != expected {self.model!r}")
        return self.errors


def validate(zip_path: str, model: str | None = None) -> list[str]:
    with zipfile.ZipFile(zip_path) as zf:
        try:
            c = Checker(zf, model)
            errors = c.run()
            for w in c.warnings:
                print("WARN:", w)
            return errors
        except Fail as e:
            return [str(e)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("zip")
    ap.add_argument("--model", help="expected base model handle (default: any allowed)")
    a = ap.parse_args()
    errors = validate(a.zip, a.model)
    for e in errors:
        print("FAIL:", e)
    print("OK" if not errors else f"{len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
