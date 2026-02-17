"""Integration test script for DataSherlock API."""

import asyncio
import httpx
import json
from io import BytesIO
import csv
import sys

BASE_URL = "http://127.0.0.1:8000"
TEST_RESULTS = {"passed": 0, "failed": 0}


async def test_health():
    """Test /health endpoint."""
    print("\n=== Testing /health ===")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{BASE_URL}/health", timeout=5.0)
        assert response.status_code == 200
        assert response.json()["status"] == "ok"
        print("[PASS] /health endpoint works")
        TEST_RESULTS["passed"] += 1
    except Exception as e:
        print(f"[FAIL] /health failed: {e}")
        TEST_RESULTS["failed"] += 1


async def test_root():
    """Test root endpoint."""
    print("\n=== Testing / ===")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{BASE_URL}/", timeout=5.0)
        assert response.status_code == 200
        assert response.json()["success"] is True
        print("[PASS] Root endpoint works")
        TEST_RESULTS["passed"] += 1
    except Exception as e:
        print(f"[FAIL] Root endpoint failed: {e}")
        TEST_RESULTS["failed"] += 1


async def test_upload_csv():
    """Test CSV upload and analysis."""
    print("\n=== Testing POST /upload (CSV) ===")
    try:
        csv_buffer = BytesIO()
        writer = csv.DictWriter(csv_buffer, fieldnames=["name", "age", "email"])
        writer.writeheader()
        writer.writerow({"name": "Alice", "age": 30, "email": "alice@example.com"})
        writer.writerow({"name": "Bob", "age": -5, "email": "bob@invalid"})
        writer.writerow({"name": "Charlie", "age": 25, "email": "charlie@example.com"})
        writer.writerow({"name": "Charlie", "age": 25, "email": "charlie@example.com"})
        csv_buffer.seek(0)

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{BASE_URL}/upload",
                files={"file": ("test.csv", csv_buffer, "text/csv")},
                timeout=10.0,
            )

        assert response.status_code == 200, f"Status: {response.status_code}, Body: {response.text}"
        data = response.json()
        assert data["success"] is True
        assert "scan_id" in data
        assert data["summary"]["total_rows"] == 4
        assert data["summary"]["total_issues"] > 0
        assert data["summary"]["integrity_score"] < 100

        print(f"[PASS] CSV upload works")
        print(f"  Scan ID: {data['scan_id']}")
        print(f"  Rows: {data['summary']['total_rows']}")
        print(f"  Issues: {data['summary']['total_issues']}")
        print(f"  Integrity Score: {data['summary']['integrity_score']}/100")
        TEST_RESULTS["passed"] += 1
        return data["scan_id"]
    except Exception as e:
        print(f"[FAIL] CSV upload failed: {e}")
        TEST_RESULTS["failed"] += 1
        return None


async def test_upload_json():
    """Test JSON upload and analysis."""
    print("\n=== Testing POST /upload (JSON) ===")
    try:
        json_data = [
            {"id": 1, "username": "user1", "balance": 100.50, "date": "2024-01-01"},
            {"id": 2, "username": "user2", "balance": -50.00, "date": "invalid_date"},
            {"id": 3, "username": None, "balance": 200.00, "date": "2024-01-03"},
        ]
        json_buffer = BytesIO(json.dumps(json_data).encode())

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{BASE_URL}/upload",
                files={"file": ("test.json", json_buffer, "application/json")},
                timeout=10.0,
            )

        assert response.status_code == 200, f"Status: {response.status_code}, Body: {response.text}"
        data = response.json()
        assert data["success"] is True
        assert "scan_id" in data
        assert data["summary"]["total_rows"] == 3

        print(f"[PASS] JSON upload works")
        print(f"  Scan ID: {data['scan_id']}")
        print(f"  Rows: {data['summary']['total_rows']}")
        print(f"  Issues: {data['summary']['total_issues']}")
        TEST_RESULTS["passed"] += 1
        return data["scan_id"]
    except Exception as e:
        print(f"[FAIL] JSON upload failed: {e}")
        TEST_RESULTS["failed"] += 1
        return None


async def test_get_report(scan_id):
    """Test GET /report/{scan_id}."""
    if not scan_id:
        print("\n=== Skipping GET /report/{scan_id} (no scan_id) ===")
        return

    print("\n=== Testing GET /report/{scan_id} ===")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{BASE_URL}/report/{scan_id}", timeout=5.0)

        assert response.status_code == 200, f"Status: {response.status_code}, Body: {response.text}"
        data = response.json()
        assert data["success"] is True
        assert "report" in data

        print(f"[PASS] GET /report/{scan_id} works")
        TEST_RESULTS["passed"] += 1
    except Exception as e:
        print(f"[FAIL] GET /report failed: {e}")
        TEST_RESULTS["failed"] += 1


async def test_history():
    """Test GET /history."""
    print("\n=== Testing GET /history ===")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{BASE_URL}/history?limit=10", timeout=5.0)

        assert response.status_code == 200, f"Status: {response.status_code}, Body: {response.text}"
        data = response.json()
        assert data["success"] is True
        assert "reports" in data
        assert isinstance(data["reports"], list)

        print(f"[PASS] GET /history works")
        print(f"  Total reports: {data['count']}")
        TEST_RESULTS["passed"] += 1
    except Exception as e:
        print(f"[FAIL] GET /history failed: {e}")
        TEST_RESULTS["failed"] += 1


async def test_openapi():
    """Test OpenAPI schema endpoint."""
    print("\n=== Testing GET /openapi.json ===")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{BASE_URL}/openapi.json", timeout=5.0)

        assert response.status_code == 200
        data = response.json()
        assert "openapi" in data
        assert "paths" in data
        print(f"[PASS] OpenAPI schema available")
        TEST_RESULTS["passed"] += 1
    except Exception as e:
        print(f"[FAIL] OpenAPI schema failed: {e}")
        TEST_RESULTS["failed"] += 1


async def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("DataSherlock API Integration Tests")
    print("=" * 60)

    await test_health()
    await test_root()
    await test_openapi()

    scan_id_1 = await test_upload_csv()
    scan_id_2 = await test_upload_json()

    await test_get_report(scan_id_1)
    await test_history()

    print("\n" + "=" * 60)
    print(f"Results: {TEST_RESULTS['passed']} passed, {TEST_RESULTS['failed']} failed")
    print("=" * 60 + "\n")

    return TEST_RESULTS["failed"] == 0


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
