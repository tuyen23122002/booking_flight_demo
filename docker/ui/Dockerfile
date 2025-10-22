# Use Python 3.9 on Debian Buster as the base image
FROM python:3.10-buster
ENV APPLICATION_SERVICE=/booking-ui

# Set the working directory in the container
WORKDIR $APPLICATION_SERVICE
ENV PYTHONPATH "${PYTHONPATH}:$APPLICATION_SERVICE"


# Copy only the requirements.txt file initially to leverage Docker cache
COPY ui/requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir https://minio.dev.ftech.ai/lib-packages/comet-8.3.0rc22-py3-none-any.whl

# Copy the rest of the application
COPY ./ui ./ui

# Move public folder to the root of the application
RUN mv ui/public .

# Expose port 8000 to the host
EXPOSE 8006

# Define the command to run the application
CMD ["chainlit", "run", "ui/app.py", "--host", "0.0.0.0", "--port", "8006"]
