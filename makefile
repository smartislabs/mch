PYTEST_ARGS ?=

.PHONY: test build clean coverage

test:
	docker compose run --build --rm netlab \
		uv run --no-sync pytest \
		--cov=mch \
		--cov-branch \
		--cov-report=term-missing \
		--cov-report=html:/reports/coverage \
		$(PYTEST_ARGS)

build:
	docker compose build netlab

clean:
	docker compose down