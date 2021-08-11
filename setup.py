from setuptools import setup

setup(
    name="brainlib",
    description="The BrainLib framework for Hyperdimensional Computing",
    author="BrainLib Team",
    version="0.0.1",
    packages=[
        "brainlib",
        "brainlib.webserver",
        "brainlib.pipeline",
        "brainlib.pipeline.configuration",
        "brainlib.pipeline.constraints",
        "brainlib.pipeline.profiling",
        "brainlib.pipeline.execution",
        "brainlib.vsa",
        "brainlib.dsl",
    ],
    package_data={
        "brainlib.webserver": [
            "static/*",
            "static/css/*",
            "static/img/*",
            "static/js/*",
        ]
    },
    install_requires=["flask", "gevent", "ray[default]", "numpy>=1.21", "typing_utils"],
    classifiers=[
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
    ],
    zip_safe=False,
)
