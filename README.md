# Brainlib web prototype

## Quickstart
The following steps are necessary:
1. [Setup requiements](#setup-requirements)
2. [Build webserver](#build-webserver)
3. Start python live environment (execute `python`)
   ```python
   from brainlib import BrainLib

   instance = BrainLib()
   ```

## Setup requirements
- Python module
    ```sh
    pip -r requirements.txt
    ```
    > Note: It is recommended using a virtualenv
- Web UI
  ```sh
  cd web
  npm i
  ```

## Build webserver
```sh
python build_web.py
```

## Install package locally
```sh
python setup.py install
```

## Package module including UI
```sh
python -m build
```
> Note: for distributing, see [Uploading the distribution archives](https://packaging.python.org/tutorials/packaging-projects/#uploading-the-distribution-archives)

## Optional: Start development server
This is only recommended while developing the web frontend
```sh
cd web
npm run serve
```
> Note: CORS is currently not setup, therefore the api part does not work in combination with the development server

## Usage
```python
from brainlib import BrainLib

instance = BrainLib()
```
- By default, the server is started on http://localhost:8080
- The server is started as daemon thread, therefore if the main process exits, the server is shut down
- Therefore, it is recommended to use the interactive mode
- If you want to start the webserver blocking, you can use the `BrainLib.start_webserver` method
  ```python
  from brainlib import BrainLib, Config

  instance = BrainLib(Config(start_webserver=False))
  instance.start_webserver()
  ```
  ```python
  from brainlib import BrainLib

  instance = BrainLib()
  
  ```