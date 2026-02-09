"""
Setup configuration for GenAI Data Assistant
"""

from setuptools import setup, find_packages

# Read the main requirements
with open('requirements.txt') as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

# Read the test requirements
with open('tests/requirements.txt') as f:
    test_requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

# Filter out optional comments
requirements = [req.split('#')[0].strip() for req in requirements if req.strip() and not req.startswith('#')]
test_requirements = [req.split('#')[0].strip() for req in test_requirements if req.strip() and not req.startswith('#')]

setup(
    name='genai-data-assistant',
    version='1.0.0',
    description='An intelligent chatbot powered by Databricks Genie for data analysis',
    author='Databricks',
    author_email='your-team@your-company.com',
    url='https://github.com/your-org/genai-data-assistant',
    
    packages=find_packages(exclude=['tests', 'tests.*']),
    
    python_requires='>=3.11',
    
    # Core dependencies
    install_requires=requirements,
    
    # Optional dependencies for different use cases
    extras_require={
        'test': test_requirements,
        'dev': test_requirements + [
            'black>=22.0.0',
            'flake8>=4.0.0',
            'mypy>=0.990',
            'pylint>=2.15.0',
        ],
        'profiling': [
            'memory-profiler>=0.60.0',
            'py-spy>=0.3.0',
        ],
        'docs': [
            'sphinx>=5.0.0',
            'sphinx-rtd-theme>=1.0.0',
        ],
        'all': test_requirements + [
            'black>=22.0.0',
            'flake8>=4.0.0',
            'mypy>=0.990',
            'pylint>=2.15.0',
            'memory-profiler>=0.60.0',
            'py-spy>=0.3.0',
            'sphinx>=5.0.0',
            'sphinx-rtd-theme>=1.0.0',
        ],
    },
    
    entry_points={
        'console_scripts': [
            'genai-data-assistant=app:main',
        ],
    },
    
    classifiers=[
        'Development Status :: 4 - Beta',
        'Environment :: Web Environment',
        'Intended Audience :: Healthcare Industry',
        'License :: Other/Proprietary License',
        'Natural Language :: English',
        'Operating System :: OS Independent',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Topic :: Internet :: WWW/HTTP :: Dynamic Content',
        'Topic :: Scientific/Engineering :: Artificial Intelligence',
    ],
    
    keywords='databricks genie data analysis ai ml',
    
    project_urls={
        'Documentation': 'https://github.com/your-org/genai-data-assistant#readme',
        'Issues': 'https://github.com/your-org/genai-data-assistant/issues',
        'Source': 'https://github.com/your-org/genai-data-assistant',
    },
)
