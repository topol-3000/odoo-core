# odoo-core — build, publish, and smoke-test the platform Odoo image.

ODOO_VERSION  ?= 17
IMAGE_VERSION ?= 0.1.0
REGISTRY      ?= ghcr.io/topol-3000
IMAGE         ?= $(REGISTRY)/odoo-core
TAG           ?= $(ODOO_VERSION)-$(IMAGE_VERSION)

.DEFAULT_GOAL := help

.PHONY: help
help: ## List available targets
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) \
		| awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-14s\033[0m %s\n",$$1,$$2}'

.PHONY: build
build: ## Build the image ($(IMAGE):$(TAG))
	docker build --build-arg ODOO_VERSION=$(ODOO_VERSION) \
		-t $(IMAGE):$(TAG) -t $(IMAGE):$(ODOO_VERSION) .

.PHONY: push
push: ## Push image tags to the registry (needs `docker login ghcr.io`)
	docker push $(IMAGE):$(TAG)
	docker push $(IMAGE):$(ODOO_VERSION)

.PHONY: smoke
smoke: ## Build + start odoo & postgres locally, then wait for health
	docker compose up --build -d
	./tests/smoke.sh

.PHONY: smoke-down
smoke-down: ## Tear down the local smoke stack and drop volumes
	docker compose down -v

.PHONY: logs
logs: ## Tail the local Odoo logs
	docker compose logs -f odoo
