# containers

A framework for managing container images and containers.

## Usage

```shell
containers build NAME
```

Build the container image defined by `NAME`. See below.

```shell
containers run NAME
```

Run the container defined by `NAME`. Each container type may define additional
options it takes after `NAME` and may behave differently in terms of the
container created etc.

## Framework

Each container `NAME` is defined by a directory, `NAME` in this repo. This
must contain a `Containerfile` for the `build` command, and any other files
there are available as context.

It may contain a file `__init__.py` which must define the following functions:

- `prerun(args):` Passed the arguments to `container`. Must return `podman_opts`,
   `run_args` where each is a list of strings used as
    
        podman {podman_opds} run {run_args}

   Note the shell is not invoked in this call. Either list may be empty. If
   `prerun` returns an empty list for `run_args` then it is set to just `NAME`.

