"""Exercise the public BreweryX API on a disposable world only."""
import os
import subprocess
import zipfile
import yaml
import quarantine as q

original = q.f.run


def check(server, report, log, names, cross):
    original(server, report, log, names, cross)
    plugins = server / "plugins"
    libs = [*plugins.glob("*.jar"), *(server / "libraries").rglob("*.jar")]
    subprocess.run(["javac", "-proc:none", "-cp", os.pathsep.join(map(str, libs)),
                    "-d", str(server), "scripts/BrewProbe.java"], check=True)
    with zipfile.ZipFile(plugins / "BrewProbe.jar", "w") as jar:
        jar.write(server / "BrewProbe.class", "BrewProbe.class")
        jar.writestr("plugin.yml", "name: BrewProbe\nmain: BrewProbe\nversion: '1'\n"
                     "api-version: '1.21'\ndepend: [BreweryX]\n")
    recipes, = plugins.glob("BreweryX/**/recipes.yml")
    text = recipes.read_text()
    rows = text.splitlines(keepends=True)
    start = next(i for i, line in enumerate(rows) if line.strip() == "recipes:")
    child = next(line for line in rows[start+1:] if line.strip() and not line.lstrip().startswith("#"))
    indent = child[:len(child) - len(child.lstrip())]
    if not indent or "ECProbeApple" in text:
        raise RuntimeError("Unexpected recipe fixture")
    entry = {"ecprobeapple": {"enabled": True, "name": "ECProbeApple",
             "ingredients": ["APPLE/3"], "cookingtime": 4, "distillruns": 0,
             "age": 0, "color": "FF8800", "difficulty": 2, "alcohol": 0}}
    rows.insert(start+1, "".join(indent + line for line in yaml.safe_dump(entry).splitlines(True)))
    recipes.write_text("".join(rows))
    for phase in ("WRITE", "READ"):
        command = "breweryrecipe ECProbeApple" if phase == "WRITE" else "brewrp ecprobeapple"
        original(server, report, log, names + ["BrewProbe"], cross,
                 console_checks=(command, "brewrecipe ECMissingRecipe"))
        lines = log.read_text(errors="replace").splitlines()
        for line in lines:
            if any(t in line.lower() for t in ("apple", "ecmissingrecipe", "boil time", " x3")) and not q.f.SENSITIVE.search(line):
                q.f.note(report, line[:180])
        checks = ("drink: ecprobeapple", "apple x3", "boil time: 4 min", "ecmissingrecipe' not found")
        q.emit(recipe_checks=[any(t in line.lower() for line in lines) for t in checks])
        if not all(any(t in line.lower() for line in lines) for t in checks):
            raise RuntimeError("Recipe command output mismatch")
        if "[BrewProbe] EC_APPLE_" + phase not in log.read_text(errors="replace"):
            raise RuntimeError("Brew verification missing")
        q.emit(phase=phase, recipe="ECProbeApple", quality=8)


q.f.run = check
os.environ["FOCUS"] = "BreweryX,BreweryXRecipes"
raise SystemExit(q.main())
