"""Стартовые тесты клиента из предыдущего спринта."""

import os

import pytest
import requests
from dotenv import load_dotenv

from api_client import CourierAPIClient
from models import CourierModel

load_dotenv()


@pytest.fixture(scope="session")
def client():
    """Создаёт клиент API один раз на всю сессию."""
    base_url = os.getenv("API_BASE_URL", "http://127.0.0.1:5001/api")
    token = os.getenv("AUTH_TOKEN", "test_token_123")
    return CourierAPIClient(base_url, token)


@pytest.fixture
def new_courier_data():
    """Возвращает данные для создания курьера."""
    return {
        "first_name": "Мария",
        "last_name": "Сидорова",
        "phone": "+79997654321",
    }


@pytest.mark.usefixtures("fake_server")
class TestCourierClient:
    """Проверяет получение, создание и удаление курьера."""

    def test_get_courier_by_id(self, client):
        """Получает курьера, который уже есть на сервере."""
        courier = client.get_courier_by_id(1)
        validated = CourierModel(**courier)
        assert courier["id"] == 1, "Убедитесь, что получен курьер с id=1."
        assert courier["first_name"] == "Иван", "API вернул неправильное имя."

    def test_create_courier(self, client, new_courier_data):
        """Создаёт курьера с переданными данными."""
        result = client.create_courier(new_courier_data)
        assert "id" in result, "У созданного курьера нет id."
        assert result["first_name"] == new_courier_data["first_name"]

    def test_get_nonexistent_courier_raises(self, client):
        """Ожидает HTTPError при запросе несуществующего курьера."""
        with pytest.raises(requests.exceptions.HTTPError):
            client.get_courier_by_id(99999)

    def test_delete_courier(self, client):
        """Удаляет курьера, который уже есть на сервере."""
        result = client.delete_courier(2)
        assert result == {"status": "deleted"}, "API не подтвердил удаление."

    def test_update_courier(self, client):
        """Обновляет имя курьера и проверяет изменения."""
        new_courier_data = {
            "first_name": "Иван",
            "last_name": "Петров",
            "phone": "+79990000001",
        }
        created = client.create_courier(new_courier_data)
        courier_id = created["id"]
        updated = client.update_courier(courier_id, {"first_name": "Петр"})
        assert updated["first_name"] == "Петр", "Имя не обновилось."

    def test_delete_then_get_returns_404(self, client):
        """Проверяет, что после удаления курьера GET возвращает 404."""
        new_courier_data = {
            "first_name": "Удаляемый",
            "last_name": "Курьер",
            "phone": "+79990000002",
        }
        created = client.create_courier(new_courier_data)
        courier_id = created["id"]
        client.delete_courier(courier_id)
        with pytest.raises(requests.exceptions.HTTPError):
            client.get_courier_by_id(courier_id)

    def test_create_courier_without_first_name_raises(self, client):
        """Создание курьера без first_name вызывает ошибку."""
        bad_data = {"last_name": "Без имени", "phone": "+79990000003"}
        with pytest.raises(requests.exceptions.HTTPError):
            client.create_courier(bad_data)

    def test_update_nonexistent_courier_raises(self, client):
        """Обновление несуществующего курьера вызывает ошибку."""
        with pytest.raises(requests.exceptions.HTTPError):
            client.update_courier(99999, {"first_name": "Несуществующий"})