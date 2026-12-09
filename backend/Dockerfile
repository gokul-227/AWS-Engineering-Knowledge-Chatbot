FROM public.ecr.aws/lambda/python:3.12

# Install build dependencies
RUN dnf install -y gcc gcc-c++ python3-devel && dnf clean all

COPY requirements.txt ${LAMBDA_TASK_ROOT}
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . ${LAMBDA_TASK_ROOT}/

CMD [ "main.handler" ]
