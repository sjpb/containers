Run claude code in a container, with the current directory mounted in at
`/home/$CWD`. The container is named `claude-$CWD`.

A claude OIDC token must be provided as a podman secret to auth.

First run `claude setup-token` and follow the prompts. Then generate the podman
secret:

```shell
printf '%s' 'sk-ant-oat01-...' | podman secret create claude_token -
```

Other directories may be mounted in by passing additional options, e.g.

```shell
containers run claude -v ~/some_dir:/home/some_dir`
```

The container includes a tool `/usr/local/bin/transcript` which outputs the
session history as Markdown. Note if this is redirected to a path, it is
accessible in the current directory
