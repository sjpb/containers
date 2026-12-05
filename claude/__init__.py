#import subprocess
import os
cwd = os.getcwd()

def prerun(args):
    run_args = [
        "-it",
        "-v",
        f"{cwd}:/home/{os.path.basename(cwd)}",
        #"--secret", "claude_token,type=env,target=CLAUDE_CODE_OAUTH_TOKEN",
        "--workdir", f"/home/{os.path.basename(cwd)}",
        "--name", f"claude-{os.path.basename(cwd)}",
        "claude",
    ]
    return [], run_args
