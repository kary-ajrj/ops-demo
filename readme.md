#### Github API used
- API [doc](https://docs.github.com/en/rest/gists/gists?apiVersion=2022-11-28#list-gists-for-a-user).

#### Rate limit
- Github can send either 403 or 429 and code handles that accordingly:
    - Handling rate limit :
[Source](https://docs.github.com/en/rest/using-the-rest-api/troubleshooting-the-rest-api?apiVersion=2026-03-10#rate-limit-errors)
    - Rate limit details: [Source](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api?apiVersion=2026-03-10#primary-rate-limit-for-unauthenticated-users)

#### Validation
- Since username is a user input for this app, it must be validated.
- Pattern and length rules follow GitHub's [documented](https://docs.github.com/en/enterprise-server@3.21/admin/managing-iam/iam-configuration-reference/username-considerations-for-external-authentication) username rules.

#### Error codes
- 400 - Invalid username
- 404 - GitHub says the user doesn't exist (Passed through).
- 429 - GitHub rate limit hit, Retry-After forwarded.
- 502 - GitHub returned an error, a bad response, or the connection failed (The fault is upstream, and we keep 500 for our own bugs).
- 504 - Request to GitHub timed out.

#### Setup
- venv has been used
    - ``python3 -m venv venv``
    - ``source venv/bin/activate``
- To start the app on local machine using the above activated virtual environment
    - ``pip install fastapi uvicorn httpx pytest``
    - ``uvicorn app.main:app --reload --env-file=.env``
- Created `requirements.txt` using ``pip3 freeze > requirements.txt``

#### To run tests
- pytest

#### Dockerise
- Once your dependencies have been verified, run `pip3 freeze > requirements.txt` to pin them.
- Going forward in the repo you can run `pip install --no-cache-dir -r requirements.txt`
- To build docker image `docker build -t gist-api .`
- To run docker container from that image `docker run --env-file .env --rm -p 8080:8080 gist-api`
- To debug inside docker container via shell `docker exec -it <containerID> sh`
- A demo of multi-stage docker file has been added.
- Test stage runs the test during build `docker build --target test .` and if they succeed the test docker image is created. The advantage of this approach is that the tests are run on the shipped image. Trade-off: slower than running pytest directly, and test reports need extra steps to get out of the build.

#### Possible enhancements
- Segregate the `requirements.txt` so that dev deps (like test libraries) are not part of docker image/container.
- Pagination, caching.

#### Github Action workflows
- `ci.yml` and `promotion.yml` are the two workflows.
- First, the unit and integration tests are run in the pipeline. If those succeed, then the docker image is created and pushed into the Github container registry.
- Thereafter, the same image is tagged as `staging`. Conceptually showing automatic deployment to non-prod environment.
- Then a manually triggered workflow for production that needs approval and SHA of staging build. Conceptually showing production deployment of the same artefact (promotion).

#### K8S
I have used Rancher desktop, which is single node cluster (worker and control plane are the same node).
- `kubectl -n gist rollout status deploy`
- `kubectl -n gist rollout history deploy`
- `kubectl apply -f k8s/`