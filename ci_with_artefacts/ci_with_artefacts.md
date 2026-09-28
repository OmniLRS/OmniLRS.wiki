# CI With Artefacts

## Overview
[placeholder]

## Workflow
[placeholder]

## Gotchas
[placeholder]

1. Keeping the assets baked into the base image in sync with those needed by the CI tests

The main Dockerfile does not copy the assets dir and they are not uploaded to cloud (both dockerignored and artefactsignored). 
This saves a large amount of copy time, as well as upload time.

Therefore, the base image needs to be re-generated before any test that uses a new asset is added to CI.
When making an entirely new CI test that needs a new asset, you must regenerate the base image (it's good practice to regenerate the base image periodically anyways).