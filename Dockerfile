# Use an official lightweight Python image.
FROM python:3.12-slim

# Set environment variables.
ENV HOST=0.0.0.0
ENV PORT=5000
ENV DEBUG=False
ENV AUTHORIZED_KEYS=API_SERVICE_1,API_SERVICES_2
ENV API_URL=http://llm.myapi.home:1234/v1
# Set working directory to /app
WORKDIR /app

# Copy the current directory contents into the container at /app
ADD . /app

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Make port 80 available to the world outside this container
EXPOSE 5000

# Run app.py when the container launches
CMD ["python", "app.py"]