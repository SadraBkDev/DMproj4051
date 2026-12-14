# DM_Project
# MetroCrypt | Encrypted Message Travel Passport

A discrete mathematics project on weighted graphs, route comparison, and cryptographic verification using a simulated Tehran Metro network.

**Starter status:** This package includes the map, the core and bonus module scaffolds, and all test suites. The application and bonus functions still contain `TODO`s that raise `NotImplementedError`. The examples below describe the expected results after implementation.

## 1. Problem Overview

Ali sends an encrypted message from one metro station to Mohsen at another. Ali signs the header hash. Each station validates the incoming passport and adds a signed stamp to the travel record. At the destination, Mohsen verifies the message and the recorded journey, compares the route with the fastest available route, and reports the first inconsistent stamp position when one can be identified.

Each vertex represents a station on a specific active line. An undirected edge carries the travel or transfer time in seconds. Dijkstra finds the shortest nominal travel time. Yen lists simple paths in cost order so the recorded route can be ranked.

~~~text
D      = sum of edge times on the recorded route
D*     = shortest nominal time between origin and destination
A      = timestamp of last stamp - timestamp of first stamp
delta  = D - D*
delay  = A - D
~~~

X25519 and HKDF derive the message key. AES-GCM encrypts and authenticates the message. SHA-256 links the stamps into a hash chain, and Ed25519 signs the header hash and each stamp.

## 2. Repository Structure and Implementation Order

The ZIP contains this README, the project guide, and the working directory for the starter code.

~~~text
DMproj4051/
├── README.md  # Setup, examples, and test commands
├── MetroCrypt-Project-Guide.pdf  # Assignment specification and appendices
└── MetroCrypt-Starter/  # Working directory for terminal commands
    ├── main.py  # CLI entry point
    ├── pytest.ini  # Test discovery configuration
    ├── .gitignore  # Local environments, editor files, caches, and demo outputs
    ├── data/
    │   └── tehran_metro.json  # Supplied Tehran Metro map
    ├── metrocrypt/
    │   ├── __init__.py
    │   ├── __main__.py
    │   ├── metro/  # Graph, routing, and route comparison
    │   │   ├── __init__.py
    │   │   ├── compare.py
    │   │   ├── graph.py
    │   │   ├── routing.py
    │   │   └── resilience.py  # Bonus: edge-disjoint routes and single-edge failures
    │   ├── crypto/  # Keys, encryption, signatures, and passport format
    │   │   ├── __init__.py
    │   │   ├── chain.py
    │   │   ├── keys.py
    │   │   ├── message.py
    │   │   ├── nonce_audit.py  # Bonus: public transcript audit in the toy Schnorr model
    │   │   ├── schnorr_toy.py
    │   │   └── signing.py
    │   └── sim/  # Stations, journeys, verification, and scenarios
    │       ├── __init__.py
    │       ├── attacks.py
    │       ├── cli.py
    │       ├── journey.py
    │       ├── scenarios.py
    │       ├── station.py
    │       └── verifier.py
    └── tests/  # Four core suites and two bonus suites
        ├── bonus_nonce_audit.py
        ├── bonus_resilience.py
        ├── conftest.py  # Shared pytest fixtures
        ├── test_graph.py
        ├── test_crypto.py
        ├── test_passport.py
        └── test_cli.py
~~~

### Implementation Order

| Area | Files | What to implement |
| --- | --- | --- |
| Graph and routing | `metrocrypt/metro/graph.py`, `routing.py`, `compare.py` | Load the map, implement Dijkstra, Yen and BFS, identify bridges, apply signed closures, and compare routes. |
| Cryptography and passport format | `metrocrypt/crypto/keys.py`, `signing.py`, `message.py`, `chain.py`, `schnorr_toy.py` | Generate keys, encrypt and sign messages, serialize passports, and complete the educational Schnorr example. |
| Journey and verification | `metrocrypt/sim/station.py`, `journey.py`, `verifier.py`, `attacks.py`, `scenarios.py` | Add station stamps, simulate the journey, verify passports, and prepare local test scenarios. |
| Data and command line | `data/tehran_metro.json`, `main.py`, `metrocrypt/sim/cli.py` | Use the supplied map, accept command-line options, and display the verification report. |
| Resilient routing (bonus) | `metrocrypt/metro/resilience.py` | Select an edge-disjoint primary and backup from Yen's candidates and evaluate a single-edge failure. |
| Schnorr nonce reuse audit (bonus) | `metrocrypt/crypto/nonce_audit.py` | Validate public toy transcripts and classify repeated commitments. |

Use the [project guide](MetroCrypt-Project-Guide.pdf) for the full specification and the TODO markers for implementation details.

## 3. Set Up Python

Use **Python 3.10 or later**. Run the commands from `MetroCrypt-Starter`, the directory containing `main.py`. From the directory containing this README, run:

~~~text
cd MetroCrypt-Starter
~~~

Create a virtual environment using the Python command available on your machine.

| Environment | Create the virtual environment | Activate it in the current terminal |
| --- | --- | --- |
| Windows PowerShell | `python -m venv .venv` | `.\.venv\Scripts\Activate.ps1` |
| Windows Command Prompt | `python -m venv .venv` | `.venv\Scripts\activate.bat` |
| Git Bash on Windows | `python -m venv .venv` | `source .venv/Scripts/activate` |
| macOS / Linux with Bash, Zsh, or sh | `python3 -m venv .venv` | `. .venv/bin/activate` |
| macOS / Linux with Fish | `python3 -m venv .venv` | `source .venv/bin/activate.fish` |

If Windows exposes Python through the launcher, create the environment with `py -3 -m venv .venv`. Activate the environment in each new terminal, including your editor's integrated terminal. If activation is unavailable, substitute the environment's Python executable for the first `python` in each command. Use `.\.venv\Scripts\python.exe` in Windows PowerShell or Command Prompt, `./.venv/Scripts/python.exe` in Git Bash on Windows, or `./.venv/bin/python` on macOS and Linux. You can also select that interpreter in PyCharm, VS Code, or another editor.

Once `python` points to the environment, the remaining commands work the same way across these shells. Install the development dependencies to run the application and tests together.

~~~text
python --version
python -c "import sys; print(sys.executable)"
python -m pip install "cryptography>=42" "networkx>=3.2" "pytest>=8,<10"
python -m pip check
~~~

| Install scope | Packages | Command |
| --- | --- | --- |
| Application only | `cryptography>=42` | `python -m pip install "cryptography>=42"` |
| Application and tests | Runtime dependencies plus `networkx>=3.2` and `pytest>=8,<10` | `python -m pip install "cryptography>=42" "networkx>=3.2" "pytest>=8,<10"` |

Use the commands above in place of the requirements-file command shown in Section 6.4 of the PDF.

## 4. Run the Application After Completing the TODOs

### Tehran Metro and a Normal Journey

~~~text
python main.py --help
python main.py --list-stations
python -X utf8 main.py --from tajrish@1 --to shahid-sadr@1 --scenario normal --message "Hello, Mohsen."
~~~

The Tajrish to Shahid Sadr journey should report `VALID-SHORTEST` with a nominal duration of **270 seconds**. The identifier `tajrish@1` selects Tajrish on Line 1. The `-X utf8` option selects UTF-8 mode for Python, and the CLI test suite checks a Persian message as well. Edge times in the supplied map are simulated.

### Line Transfer and Passport Export

~~~text
python -m metrocrypt passport --from darvazeh-dowlat@1 --to meydan-e-horr@2 --scenario normal --public-keys data/public_keys.json --passport-json data/passport.json
~~~

The shortest journey from Darvazeh Dowlat on Line 1 to Meydan-e Horr on Line 2 takes **705 seconds**, including a 60-second transfer. The command writes the public key directory and passport JSON for the same run. Use `--scenario alternative` to try an alternative route between the same endpoints.

### Scenarios on the Sample Maps

The numbered maps use `A=1`, `B=2`, `C=3`, and `D=4`. The first command generates M1 and M2 inside `.metrocrypt-demo/`. Run each line as a separate command.

~~~text
python -c "import json; from pathlib import Path; p=Path('.metrocrypt-demo'); p.mkdir(exist_ok=True); edges=[[1,2,3],[2,4,4],[1,3,2],[3,4,7]]; (p/'m1.json').write_text(json.dumps({'edges':edges}),encoding='utf-8'); (p/'m2.json').write_text(json.dumps({'edges':edges+[[2,3,1],[4,5,5]]}),encoding='utf-8')"
python main.py --graph .metrocrypt-demo/m1.json --from 1 --to 4 --scenario alternative
python main.py --graph .metrocrypt-demo/m2.json --from 1 --to 4 --scenario equal-time
python main.py --graph .metrocrypt-demo/m1.json --from 1 --to 4 --scenario closure --close-edge 2 4
python main.py --graph .metrocrypt-demo/m1.json --from 1 --to 4 --scenario loop
python main.py --graph .metrocrypt-demo/m1.json --from 1 --to 4 --scenario delay
python main.py --graph .metrocrypt-demo/m1.json --from 1 --to 4 --scenario replay
python main.py --toy
~~~

| Example | Expected result |
| --- | --- |
| `alternative` on M1 | A → C → D has a nominal duration of 9 seconds, 2 seconds above the shortest time. |
| `equal-time` on M2 | A different 7-second route also qualifies as `VALID-SHORTEST`. |
| `closure` on M1 | A → C → D becomes the shortest route at 9 seconds after the signed closure. |
| `loop` on M1 | The 13-second route has a 6-second difference and a loop warning. |
| `delay` on M1 | A valid shortest route takes 20 seconds in the recorded journey, with 13 seconds of delay. |
| `replay` on M1 | The first delivery succeeds and the second is rejected with a `replay` finding. |
| `--toy` | Shows numerical key agreement, the Schnorr equation, and unique commitments in the core teaching model. |

Use `--graph` to supply a map JSON file, `--k` to set the number of paths considered for ranking, `--tolerance` for the time tolerance, and `--transfer-seconds` for the transfer cost. The CLI exit codes are `0` for acceptance, `1` for a rejected passport, and `2` for invalid input.

## 5. Run the Tests

Collect all **96 core test cases** or run them once the relevant TODOs are complete. Default discovery from `MetroCrypt-Starter` covers the four core suites. Section 6 includes the bonus commands.

~~~text
python -m pytest -q
python -m pytest --collect-only -q
python -m pytest -q tests/test_graph.py
python -m pytest -q tests/test_crypto.py
python -m pytest -q tests/test_passport.py
python -m pytest -q tests/test_cli.py
~~~

| Test file | Cases |
| --- | ---: |
| `tests/test_graph.py` | 28 |
| `tests/test_crypto.py` | 27 |
| `tests/test_passport.py` | 28 |
| `tests/test_cli.py` | 13 |

After completing the core implementation, the full run should report `96 passed`.

If pytest reports `WinError 5` for its temporary directory, run this alternative. It selects a fresh temporary directory inside the project on each run. You can append a test file or a pytest discovery option to the same command.

~~~text
python -c "import sys, uuid, pytest; raise SystemExit(pytest.main(['-q','-p','no:cacheprovider','--basetemp','.pytest-metrocrypt-'+uuid.uuid4().hex,*sys.argv[1:]]))"
~~~

## 6. Run the Bonus Exercises (Appendix T)

Use the same Python environment from Section 3. Both bonus modules and their test suites ship with the starter. Complete each bonus module and the core functions it depends on before running its examples and tests. The bonus specification is in Appendix T of the project guide.

| Bonus exercise | Module to complete | Test file | Cases |
| --- | --- | --- | ---: |
| Resilient routing | `metrocrypt/metro/resilience.py` | `tests/bonus_resilience.py` | 23 |
| Schnorr nonce reuse audit | `metrocrypt/crypto/nonce_audit.py` | `tests/bonus_nonce_audit.py` | 17 |

### Resilient Routing

Find two edge-disjoint routes on M1, then evaluate them with B–D closed. The primary should take 7 seconds, and the 9-second backup should remain usable.

~~~text
python -c "from metrocrypt.metro.graph import load_graph; from metrocrypt.metro.resilience import find_resilient_pair, evaluate_single_failure; g=load_graph({'edges':[[1,2,3],[2,4,4],[1,3,2],[3,4,7]]}); result=find_resilient_pair(g,1,4,2); print(result); (_,primary),(_,backup)=result.pair; print(evaluate_single_failure(g,primary,backup,(2,4)))"
~~~

### Schnorr Nonce Reuse Audit

Use the two public transcripts from the guide's toy example. Both signatures should verify, the challenge difference modulo 11 should be 8 and invertible, and the audit should report `REUSE_EVIDENCE`.

~~~text
python -c "from metrocrypt.crypto.nonce_audit import ToyTranscript,audit_nonce_pair,compare_challenges,verify_transcript; a=ToyTranscript(9,4,6); b=ToyTranscript(9,7,4); print(verify_transcript(8,a),verify_transcript(8,b),compare_challenges(4,7)); print(audit_nonce_pair(8,a,b).name)"
~~~

### Bonus Tests and Full Test Run

Run either bonus suite on its own or both together. The final command collects and runs all **136 test cases**, including the **40 bonus cases**.

~~~text
python -m pytest -q tests/bonus_resilience.py
python -m pytest -q tests/bonus_nonce_audit.py
python -m pytest -q tests/bonus_resilience.py tests/bonus_nonce_audit.py
python -m pytest -q -o "python_files=test_*.py *_test.py bonus_*.py"
~~~

For a full run with the Windows temporary-directory workaround, use:

~~~text
python -c "import sys, uuid, pytest; raise SystemExit(pytest.main(['-q','-p','no:cacheprovider','--basetemp','.pytest-metrocrypt-'+uuid.uuid4().hex,*sys.argv[1:]]))" -o "python_files=test_*.py *_test.py bonus_*.py"
~~~

## 7. Submission

Follow the first page of the [project guide](MetroCrypt-Project-Guide.pdf) for the course's submission instructions.
