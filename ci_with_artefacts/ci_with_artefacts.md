# CI With Artefacts

## Overview
The Artefacts platform brings CI best practices standard in the software industry to robotics development.
Leveraging Artefacts while developing OmniLRS itself and applications on top of OmniLRS enables cooperation and step-by-step improvement by 
- avoiding regressions of key features when implementing new ones
- facilitating the review of new PRs
- showcase of capabilities of OmniLRS in these reference implementations

For more information on the Artefacts platform, visit [www.artefacts.com](https://www.artefacts.com)


## Workflow
1. For every Pull Request, maintainers can manually trigger an Artefacts CI run. Failing runs provide fast and actionable feedback to the contributor of what needs to be fixed before a more detailed human review.  
2. On every merge to main, the Artefacts CI run is automatically triggered to ensure that the main branch remains stable and all tests pass. A pass/fail badge at the top of the README provides a quick visual indicator of the current build status.

See [artefacts.yaml](https://github.com/OmniLRS/OmniLRS/blob/main/artefacts.yaml) for the configuration of the Artefacts CI workflow.
The tests themselves are written in [OmniLRS/tests](https://github.com/OmniLRS/OmniLRS/tree/main/test)


## Roadmap
[Contributions very welcome!]

- Write new tests that ensure that key capabilities of OmniLRS do not regress
- Show examples of tests for applications on top of OmniLRS (e.g navigation, object recognition for autonomous lunar rover development)


## Gotchas
[To be added as they are discovered]

1. Keeping the assets baked into the base image in sync with those needed by the CI tests

The main Dockerfile does not copy the assets dir and they are not uploaded to cloud (both dockerignored and artefactsignored). 
This saves a large amount of copy time, as well as upload time.

Therefore, the base image needs to be re-generated before any test that uses a new asset is added to CI.
When making an entirely new CI test that needs a new asset, you must regenerate the base image (it's good practice to regenerate the base image periodically anyways).