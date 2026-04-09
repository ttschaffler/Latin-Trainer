from datetime import datetime

from app.models import Category


def _seed_category(db, name="Food & Dining"):
    cat = Category(name=name, description="Test category", color="#EF4444")
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


class TestCreateExpense:
    def test_create_expense_without_category(self, client):
        response = client.post(
            "/api/v1/expenses/",
            json={
                "amount": 25.50,
                "description": "Lunch at cafe",
                "date": "2026-04-01T12:00:00",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["amount"] == 25.50
        assert data["description"] == "Lunch at cafe"
        assert data["category_id"] is None

    def test_create_expense_with_category(self, client, db):
        cat = _seed_category(db)
        response = client.post(
            "/api/v1/expenses/",
            json={
                "amount": 42.00,
                "description": "Groceries",
                "category_id": cat.id,
                "date": "2026-04-01T12:00:00",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["category_id"] == cat.id
        assert data["category"]["name"] == "Food & Dining"

    def test_create_expense_invalid_amount(self, client):
        response = client.post(
            "/api/v1/expenses/",
            json={
                "amount": -10.0,
                "description": "Invalid",
                "date": "2026-04-01T12:00:00",
            },
        )
        assert response.status_code == 422


class TestListExpenses:
    def test_list_empty(self, client):
        response = client.get("/api/v1/expenses/")
        assert response.status_code == 200
        data = response.json()
        assert data["expenses"] == []
        assert data["total"] == 0
        assert data["total_amount"] == 0.0

    def test_list_with_expenses(self, client):
        for i in range(3):
            client.post(
                "/api/v1/expenses/",
                json={
                    "amount": 10.0 * (i + 1),
                    "description": f"Expense {i}",
                    "date": f"2026-04-0{i + 1}T12:00:00",
                },
            )
        response = client.get("/api/v1/expenses/")
        data = response.json()
        assert data["total"] == 3
        assert data["total_amount"] == 60.0

    def test_list_with_date_filter(self, client):
        client.post(
            "/api/v1/expenses/",
            json={
                "amount": 20.0,
                "description": "Old expense",
                "date": "2026-01-01T12:00:00",
            },
        )
        client.post(
            "/api/v1/expenses/",
            json={
                "amount": 30.0,
                "description": "New expense",
                "date": "2026-04-01T12:00:00",
            },
        )
        response = client.get(
            "/api/v1/expenses/",
            params={"start_date": "2026-03-01T00:00:00"},
        )
        data = response.json()
        assert data["total"] == 1
        assert data["expenses"][0]["description"] == "New expense"


class TestGetExpense:
    def test_get_existing(self, client):
        create_resp = client.post(
            "/api/v1/expenses/",
            json={
                "amount": 15.0,
                "description": "Coffee",
                "date": "2026-04-01T12:00:00",
            },
        )
        expense_id = create_resp.json()["id"]
        response = client.get(f"/api/v1/expenses/{expense_id}")
        assert response.status_code == 200
        assert response.json()["description"] == "Coffee"

    def test_get_nonexistent(self, client):
        response = client.get("/api/v1/expenses/9999")
        assert response.status_code == 404


class TestUpdateExpense:
    def test_update_amount(self, client):
        create_resp = client.post(
            "/api/v1/expenses/",
            json={
                "amount": 10.0,
                "description": "Original",
                "date": "2026-04-01T12:00:00",
            },
        )
        expense_id = create_resp.json()["id"]
        response = client.patch(
            f"/api/v1/expenses/{expense_id}",
            json={"amount": 20.0},
        )
        assert response.status_code == 200
        assert response.json()["amount"] == 20.0

    def test_update_nonexistent(self, client):
        response = client.patch(
            "/api/v1/expenses/9999",
            json={"amount": 20.0},
        )
        assert response.status_code == 404


class TestDeleteExpense:
    def test_delete_existing(self, client):
        create_resp = client.post(
            "/api/v1/expenses/",
            json={
                "amount": 10.0,
                "description": "To delete",
                "date": "2026-04-01T12:00:00",
            },
        )
        expense_id = create_resp.json()["id"]
        response = client.delete(f"/api/v1/expenses/{expense_id}")
        assert response.status_code == 204

        response = client.get(f"/api/v1/expenses/{expense_id}")
        assert response.status_code == 404

    def test_delete_nonexistent(self, client):
        response = client.delete("/api/v1/expenses/9999")
        assert response.status_code == 404
