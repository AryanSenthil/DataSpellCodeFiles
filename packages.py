import subprocess

# List of packages to uninstall
packages = [
    'tensorflow', 'tensorflow-base', 'tensorflow-datasets',
    'tensorflow-estimator', 'tensorflow-io-gcs-filesystem', 'tensorflow-metadata',
    'tensorflow-intel'
]

# Uninstall packages
for pkg in packages:
    subprocess.run(f"pip uninstall {pkg} -y", shell=True, check=True)

#%%
import subprocess

# Uninstall Keras and Keras Preprocessing
subprocess.run("pip uninstall keras -y", shell=True, check=True)
subprocess.run("pip uninstall keras-preprocessing -y", shell=True, check=True)
