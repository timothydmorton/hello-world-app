def test_hello_endpoint(client, sample_hello_response):
    """Test the /api/hello endpoint returns expected response."""
    response = client.get("/api/hello")
    assert response.status_code == 200
    assert response.json() == sample_hello_response


def test_root_endpoint(client):
    """Test the root endpoint returns expected response."""
    response = client.get("/")
    assert response.status_code == 200
    assert "Hello World API is running!" in response.json()["message"]
