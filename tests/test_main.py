def test_create_address(client):
    response = client.post(
        "/addresses/",
        json={
            "name": "Home",
            "street": "123 Main St",
            "city": "Springfield",
            "state": "IL",
            "country": "USA",
            "latitude": 39.7817,
            "longitude": -89.6501
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Home"
    assert "id" in data

def test_create_address_invalid_latitude(client):
    response = client.post(
        "/addresses/",
        json={
            "name": "Invalid Location",
            "street": "123 Main St",
            "city": "Springfield",
            "state": "IL",
            "country": "USA",
            "latitude": 100.0, # Invalid, > 90
            "longitude": -89.6501
        },
    )
    assert response.status_code == 422 # Unprocessable Entity (Validation Error)

def test_read_addresses(client):
    # Create one first
    client.post("/addresses/", json={"name": "Test1", "street": "S1", "city": "C1", "state": "ST", "country": "US", "latitude": 10.0, "longitude": 20.0})
    client.post("/addresses/", json={"name": "Test2", "street": "S2", "city": "C2", "state": "ST", "country": "US", "latitude": 30.0, "longitude": 40.0})
    
    response = client.get("/addresses/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2

def test_read_address_by_id(client):
    create_response = client.post("/addresses/", json={"name": "Test3", "street": "S3", "city": "C3", "state": "ST", "country": "US", "latitude": 10.0, "longitude": 20.0})
    address_id = create_response.json()["id"]

    response = client.get(f"/addresses/{address_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Test3"

    response_not_found = client.get("/addresses/999")
    assert response_not_found.status_code == 404

def test_update_address(client):
    create_response = client.post("/addresses/", json={"name": "Old Name", "street": "S", "city": "C", "state": "ST", "country": "US", "latitude": 0.0, "longitude": 0.0})
    address_id = create_response.json()["id"]

    update_response = client.put(f"/addresses/{address_id}", json={"name": "New Name"})
    assert update_response.status_code == 200
    assert update_response.json()["name"] == "New Name"
    # Ensure other fields remained intact
    assert update_response.json()["city"] == "C"

def test_delete_address(client):
    create_response = client.post("/addresses/", json={"name": "ToDelete", "street": "S", "city": "C", "state": "ST", "country": "US", "latitude": 0.0, "longitude": 0.0})
    address_id = create_response.json()["id"]

    delete_response = client.delete(f"/addresses/{address_id}")
    assert delete_response.status_code == 204

    # Verify it is gone
    response_not_found = client.get(f"/addresses/{address_id}")
    assert response_not_found.status_code == 404

def test_proximity_search(client):
    # Setup central point (Paris)
    paris_lat, paris_lon = 48.8566, 2.3522
    
    # Add an address exactly in Paris
    client.post("/addresses/", json={"name": "Eiffel Tower", "street": "Champ de Mars", "city": "Paris", "state": "IDF", "country": "France", "latitude": 48.8584, "longitude": 2.2945})

    # Add an address close to Paris (Versailles, ~16km away)
    client.post("/addresses/", json={"name": "Palace of Versailles", "street": "Place d'Armes", "city": "Versailles", "state": "IDF", "country": "France", "latitude": 48.8014, "longitude": 2.1204})

    # Add an address far from Paris (Berlin, ~878km away)
    client.post("/addresses/", json={"name": "Brandenburg Gate", "street": "Pariser Platz", "city": "Berlin", "state": "Berlin", "country": "Germany", "latitude": 52.5163, "longitude": 13.3777})

    # Search within 20km of Paris center
    response = client.get(f"/addresses/search/proximity?latitude={paris_lat}&longitude={paris_lon}&distance_km=20")
    assert response.status_code == 200
    data = response.json()
    
    # Should find Eiffel Tower and Versailles, but not Berlin
    assert len(data) == 2
    names = [addr["name"] for addr in data]
    assert "Eiffel Tower" in names
    assert "Palace of Versailles" in names
    assert "Brandenburg Gate" not in names

    # The result should contain the calculated distance
    assert "distance_km" in data[0]
