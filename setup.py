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
        "brainlib.pipelie.constraints",
        "brainlib.pipeline.profiling",
    ],
    package_data={
        "brainlib.webserver": [
            "static/*",
            "static/css/*",
            "static/img/*",
            "static/js/*",
        ]
    },
    install_requires=["flask", "gevent"],
    classifiers=[
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
    ],
    zip_safe=False,
)
