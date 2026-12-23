import sys,pathlib,tempfile;sys.path.insert(0,'tests');import closure
R=pathlib.Path('/root/wt')
def t(gitpid):
    f=pathlib.Path(tempfile.mktemp());f.write_text(f'''100 execve("/usr/bin/python3", ["python3"], 0x0) = 0
100 clone(child_stack=NULL, flags=SIGCHLD) = 200
200 +++ exited with 0 +++
300 execve("/usr/bin/git", ["git"], 0x0) = 0
300 clone3({{flags=CLONE_VM|CLONE_THREAD}}, 88) = {gitpid}
{gitpid} openat(AT_FDCWD</root/wt>, "LICENSE", O_RDONLY) = 3</root/wt/LICENSE>
''');return sorted(closure.strace_files(f,inert=True))
print('fresh pid',t(400));print('reused pid',t(200))
