# PyRunner

A lightweight, cross-platform script runner inspired by **npm scripts**. Store reusable commands in `scripts.json` files and execute them by name from anywhere.

PyRunner supports both **local** and **global** script collections with automatic priority handling.

---

# Features

* 🚀 Run scripts by name
* 📁 Local and global script collections
* 🔍 Automatic script lookup
* ⭐ Local scripts take priority over global scripts
* 📋 List available local and global scripts
* 📄 Use a custom `scripts.json` file
* 💻 Cross-platform (Windows, Linux, macOS)
* ⚡ No external dependencies

---

# Script Locations

PyRunner supports three sources of scripts.

## Local Scripts

Located in the current working directory.

```text
project/
│
├── scripts.json
└── ...
```

These scripts are intended for a single project.

---

## Global Scripts

Stored next to the PyRunner executable.

```text
PyRunner/
│
├── runner.py
├── scripts/
│   └── scripts.json
└── ...
```

These scripts are available from every directory.

---

## Custom Script File

You may specify any `scripts.json` file.

```bash
py runner.py --file D:/Configs/scripts.json build
```

---

# Configuration

Example `scripts.json`

```json
{
    "scripts": {
        "start": "python app.py",
        "build": "python build.py",
        "clean": "python clean.py",
        "test": "pytest"
    }
}
```

---

# Running Scripts

## Automatic Mode (Default)

```bash
py runner.py build
```

Search order:

1. Local `scripts.json`
2. Global `scripts/scripts.json`

If a script exists in both locations, the **local script is executed**.

If one of the configuration files doesn't exist, it is simply ignored.

---

## Local Only

```bash
py runner.py --local build
```

or

```bash
py runner.py -l build
```

Only the local `scripts.json` is searched.

Global scripts are ignored.

---

## Global Only

```bash
py runner.py --global build
```

or

```bash
py runner.py -g build
```

Only the global `scripts/scripts.json` is searched.

Local scripts are ignored.

---

---

# Installation

## Using the Batch File (Windows)

PyRunner includes a `pyr.bat` file so you don't have to type `py runner.py` every time.

Instead of:

```bash
py runner.py build
```

you can simply use:

```bash
pyr build
```

## Make `pyr` Available Everywhere

To use `pyr` from any terminal:

1. Place `pyr.bat` and `runner.py` in the same directory.
2. Add that directory to your system's **PATH** environment variable.
3. Open a new terminal.

Now you can run PyRunner from any location:

```bash
pyr build
pyr list
pyr doctor
```

## Linux / macOS

PyRunner includes a `pyr` shell script. To use it as a command from anywhere:

### Make the script executable

```bash
chmod +x pyr
```

### Add it to your PATH

Move the `pyr` script to a directory that's already in your `PATH`, for example:

```bash
sudo mv pyr /usr/local/bin/
```

> **Note:** Ensure `runner.py` remains in the same directory as the `pyr` script, since the script executes `runner.py`.

### Verify the installation

Open a new terminal and run:

```bash
pyr --help
```

You can now use PyRunner from any directory:

```bash
pyr build
pyr list
pyr -g update
pyr --local build
pyr --file ~/configs/scripts.json build
```

## macOS

PyRunner includes a `pyr` shell script. To use it as a command from anywhere:

### Make the script executable

```bash
chmod +x pyr
```

### Add it to your PATH

Move the `pyr` script to a directory that's already in your `PATH`, such as `/usr/local/bin` (Intel Macs) or `/opt/homebrew/bin` (Apple Silicon Macs):

```bash
sudo mv pyr /usr/local/bin/
```

or

```bash
sudo mv pyr /opt/homebrew/bin/
```

> **Note:** Ensure `runner.py` remains in the same directory as the `pyr` script, since the script executes `runner.py`.

### Verify the installation

Open a new Terminal window and run:

```bash
pyr --help
```

You can now use PyRunner from any directory:

```bash
pyr build
pyr list
pyr -g update
pyr --local build
pyr --file ~/configs/scripts.json build
```


## Custom Configuration

```bash
py runner.py --file ./configs/scripts.json build
```

Only the specified configuration file is used.

---

# Listing Scripts

Display every available script.

```bash
py runner.py list
```

Example:

```text
Local Scripts
-------------
build      python build.py
clean      python clean.py
start      python app.py

Global Scripts
--------------
git-clean  git clean -fd
update     winget upgrade --all
serve      python -m http.server
```

Missing configuration files are skipped automatically.

---

## List Local Scripts

```bash
py runner.py list --local
```

---

## List Global Scripts

```bash
py runner.py list --global
```

---

## List Custom File

```bash
py runner.py list --file ./configs/scripts.json
```

---

# Priority Rules

Default behavior:

```
Local Script
    ↓
Global Script
```

Example

Local

```json
{
    "scripts": {
        "build": "python build.py"
    }
}
```

Global

```json
{
    "scripts": {
        "build": "docker compose build"
    }
}
```

Running

```bash
py runner.py build
```

executes

```text
python build.py
```

because local scripts always have higher priority.

---

# Help

```bash
py runner.py --help
```

Displays every available command and option.

---

# Future Features

* `init` — Create a new `scripts.json`
* `add` — Add a script from the command line
* `remove` — Remove a script
* `edit` — Open the configuration in your editor
* `doctor` — Validate configuration files
* `aliases`
* Environment variables
* Sequential execution
* Parallel execution
* Colored output
* Shell auto-completion
* YAML and TOML support

---

# License

MIT License.