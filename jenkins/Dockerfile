
FROM jenkins/jenkins:lts-jdk21

USER root

COPY docker-cli/docker /usr/local/bin/docker

RUN chmod +x /usr/local/bin/docker

USER jenkins

