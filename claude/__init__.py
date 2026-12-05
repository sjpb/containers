import subprocess
import os
cwd = os.getcwd()

def prerun(args):
    
    out = subprocess.run(["podman", "secret", "list"], check=True, stdout=subprocess.PIPE, text=True).stdout
    secret_names = [line.split()[1] for line in out.splitlines()[1:]]
    print(out)
    user_secret = input(f"Select a secret ({secret_names[0]}): ").strip()
    print(f"user_secret: '{user_secret}'")
    if user_secret == "":
        user_secret = secret_names[0]
    elif user_secret not in secret_names:
        exit("FATAL: invalid name given")
    run_args = [
        "-it",
        "-v",
        f"{cwd}:/home/{os.path.basename(cwd)}",
        "--secret", f"{user_secret},type=env,target=CLAUDE_CODE_OAUTH_TOKEN",
        "--workdir", f"/home/{os.path.basename(cwd)}",
        "--name", f"claude-{os.path.basename(cwd)}",
        "claude",
    ]
    return [], run_args
