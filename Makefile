IMAGE_NAME := gcr.io/binocular-cv/charuco:latest
DOCKERFILE := Dockerfile
KUBE_GENERATE_BOARD_YAML := ../../kubernetes/charuco.yaml

.PHONY: all build push apply delete

all: build push

build:
	docker build --no-cache --platform linux/amd64 -t $(IMAGE_NAME) -f $(DOCKERFILE) .

push:
	docker push $(IMAGE_NAME)

apply:
	kubectl delete job charuco --ignore-not-found
	kubectl apply -f $(KUBE_GENERATE_BOARD_YAML)

delete:
	kubectl delete -f $(KUBE_GENERATE_BOARD_YAML) --ignore-not-found

