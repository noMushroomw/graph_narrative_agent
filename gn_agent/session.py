from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import uuid

from .contracts import digest, encoded, load, parse, require, shape

CARDS = Path(__file__).parent / "roles"


def save(path, value):
    data = (value if isinstance(value, str) else encoded(value)).encode("utf-8")
    if path.exists():
        require(path.read_bytes() == data, f"Changed artifact {path.name}. Use a new run.")
        return
    with path.open("xb") as stream:
        stream.write(data)


def invoke(args, packet):
    prompt = encoded(packet)
    with tempfile.TemporaryDirectory(prefix="gn-role-") as work:
        if args.codex:
            binary = shutil.which("codex")
            require(binary, "Codex CLI missing. Resume with a local adapter or a manual reply.")
            result = Path(work) / "reply.json"
            cmd = [binary, "exec", "--ephemeral", "--skip-git-repo-check",
                   "--ignore-user-config", "--sandbox", "read-only", "-o", str(result), "-"]
        else:
            script = args.adapter.resolve(strict=True)
            cmd = [sys.executable, "-B", str(script)]
        proc = subprocess.run(cmd, cwd=work, input=prompt.encode(), stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, timeout=args.timeout, check=False)
        require(not proc.returncode, f"Model command exited {proc.returncode}. "
                "Inspect the pending packet or run the adapter directly for diagnostics.")
        if args.codex:
            return load(result)
        return parse(proc.stdout.decode("utf-8-sig"))


class Pending(Exception):
    pass


class Blocked(Exception):
    pass


class Session:
    def __init__(self, args, snapshot=None):
        self.args = args
        self.root = args.out.resolve()
        self.steps = []
        self.used_reply = False
        manifest = self.root / "input.json"
        if snapshot is not None:
            self.root.mkdir(parents=True, exist_ok=False)
            save(manifest, snapshot)
            save(self.root / "input.sha256", digest(manifest.read_bytes()))
        self.input = load(manifest)
        require(digest(manifest.read_bytes()) == (self.root / "input.sha256").read_text(),
                "Input changed. Start a new run.")
        self.seed = digest(self.input)

    def call(self, role, payload, check):
        template = "author" if role in ("draft", "revise", "repair") else role
        rules = "\n".join((CARDS / (card + ".md")).read_text(encoding="utf-8")
                          for card in ("shared", template))
        packet = {"role": role, "instructions": rules, "input": payload}
        step = f"{len(self.steps)+1:02d}-{role}"
        request_file = self.root / (step + ".request.json")
        response_file = self.root / (step + ".result.json")
        if request_file.exists():
            request = load(request_file)
            ticket = request.pop("ticket")
            require(digest(request) == digest(packet), f"Request changed at {step}")
        else:
            ticket = uuid.uuid4().hex
            save(request_file, dict(ticket=ticket, **packet))
        packet["ticket"] = ticket
        req = digest(packet)
        if response_file.exists():
            stored = load(response_file)
            require(stored["request"] == req and stored["hash"] == digest(stored["output"]),
                    f"Stale response at {step}")
            result = stored["output"]
        elif self.args.reply and not self.used_reply:
            reply = load(self.args.reply)
            shape(reply, "ticket output")
            require(reply["ticket"] == ticket, "Reply does not match this pending request")
            self.used_reply = True
            result = reply["output"]
        elif self.args.codex or self.args.adapter:
            result = invoke(self.args, packet)
        else:
            raise Pending(f"Awaiting a reply to {request_file}")
        check(result)
        origin = (stored["origin"] if response_file.exists() else
                  "codex" if self.args.codex else "adapter" if self.args.adapter else "manual")
        record = dict(request=req, hash=digest(result), output=result, origin=origin)
        save(response_file, record)
        self.steps.append(dict(step=step, origin=origin, request=req, response=record["hash"]))
        return result

    def finish(self, files, status="accepted"):
        for filename, content in files.items():
            save(self.root / filename, content)
        receipt = dict(status=status, input=self.seed, steps=self.steps,
                       files={f: digest((self.root / f).read_bytes()) for f in files})
        save(self.root / "receipt.json", receipt)


def approved(directory):
    folder = directory.resolve()
    receipt = load(folder / "receipt.json")
    data = load(folder / "input.json")
    require(receipt["status"] == "accepted" and data["mode"] == "run"
            and digest(data) == receipt["input"], "Need an accepted, unmodified guide run")
    for name in ("guide.md", "sections.json", "graph.json"):
        require(receipt["files"][name] == digest((folder / name).read_bytes()),
                f"{name} changed after review")
    return dict(task=data["task"], documents=data["documents"], graph=load(folder / "graph.json"),
                sections=load(folder / "sections.json"), guide=(folder / "guide.md").read_text(encoding="utf-8"),
                parent=digest(receipt))
