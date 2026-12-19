import subprocess
subprocess.run(["gh", "workflow", "run", "w.yml", "--ref", "main", "-f", "lanes=one"])
