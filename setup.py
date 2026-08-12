from setuptools import setup, find_packages

def get_version():
    """Get the version number from the main module."""
    try:
        with open('src/main.py', 'r') as f:
            for line in f:
                if line.startswith('VERSION'):
                    return line.split('=')[1].strip().strip('"')
    except FileNotFoundError:
        print("Error: main.py not found in src directory.")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None
    return '1.0.0'

def get_version_from_file():
    """Try to get the version from the main module. If that fails, return the default version."""
    version = get_version()
    if version is None:
        version = '1.0.0'
    return version

setup(
    name='astar-pathfinder',
    version=get_version_from_file(),
    description='A Python implementation of the A* pathfinding algorithm for data science applications',
    url='https://github.com/samy-alderson/astar-pathfinder',
    author='Samy Alderson',
    author_email='samy.alderson@example.com',
    packages=find_packages('src'),
    package_dir={'': 'src'},
    install_requires=['numpy'],
    python_requires='>=3.7',
    include_package_data=True,
    license='MIT',
    zip_safe=False
)