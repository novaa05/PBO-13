from dataclasses import dataclass

@dataclass
class Product:
    id: str
    name: str
    price: float


@dataclass
class CartItem:
    product: Product
    quantity: int

    @property
    def subtotal(self) -> float:
        return self.product.price * self.quantity


# =======================
# repositories.py
# =======================
from typing import List
import logging
from models import Product

REPO_LOGGER = logging.getLogger("REPOSITORY")

class ProductRepository:
    def __init__(self):
        self._products = {
            "P001": Product("P001", "Laptop Gaming", 15_000_000),
            "P002": Product("P002", "Mouse Wireless", 250_000),
            "P003": Product("P003", "Keyboard Mech", 800_000),
        }
        REPO_LOGGER.info("ProductRepository initialized")

    def get_all(self) -> List[Product]:
        return list(self._products.values())

    def get_by_id(self, product_id: str) -> Product | None:
        return self._products.get(product_id)


# =======================
# services.py
# =======================
from abc import ABC, abstractmethod
from typing import List
import logging
from models import Product, CartItem

SERVICE_LOGGER = logging.getLogger("SERVICES")

class IPaymentProcessor(ABC):
    @abstractmethod
    def process(self, amount: float) -> bool:
        pass


class CashPayment(IPaymentProcessor):
    def process(self, amount: float) -> bool:
        SERVICE_LOGGER.info("Pembayaran tunai: Rp%.0f", amount)
        return True


# =======================
# CHALLENGE OCP / DIP
# =======================
class DebitCardPayment(IPaymentProcessor):
    """Implementasi pembayaran kartu debit (Challenge Sesi 13)."""

    def process(self, amount: float) -> bool:
        SERVICE_LOGGER.info("Memproses pembayaran KARTU DEBIT sebesar Rp%.0f", amount)
        SERVICE_LOGGER.info("Otorisasi kartu debit berhasil")
        return True


class ShoppingCart:
    def __init__(self):
        self._items: dict[str, CartItem] = {}

    def add_item(self, product: Product, quantity: int = 1):
        if product.id in self._items:
            self._items[product.id].quantity += quantity
        else:
            self._items[product.id] = CartItem(product, quantity)
        SERVICE_LOGGER.info("Tambah %dx %s", quantity, product.name)

    def get_items(self) -> List[CartItem]:
        return list(self._items.values())

    @property
    def total_price(self) -> float:
        return sum(item.subtotal for item in self._items.values())


# =======================
# main_app.py (ORCHESTRATOR)
# =======================
import logging
from repostories import ProductRepository
from service import IPaymentProcessor, ShoppingCart, CashPayment
from models import Product

logging.basicConfig(
    level=logging.INFO,
    format='%(name)s - %(levelname)s - %(message)s'
)

LOGGER = logging.getLogger("MAIN_APP")

class PosApp:
    def __init__(self, repository: ProductRepository, payment_processor: IPaymentProcessor):
        self.repository = repository
        self.payment_processor = payment_processor
        self.cart = ShoppingCart()
        LOGGER.info("POS App Initialized")

    def _display_menu(self):
        for p in self.repository.get_all():
            LOGGER.info(f"{p.id} | {p.name} | Rp{p.price:,.0f}")

    def _handle_add_item(self):
        product_id = input("ID Produk: ").upper()
        product = self.repository.get_by_id(product_id)
        if not product:
            LOGGER.warning("Produk tidak ditemukan")
            return
        qty = int(input("Jumlah: ") or "1")
        self.cart.add_item(product, qty)

    def _handle_checkout(self):
        total = self.cart.total_price
        if total == 0:
            LOGGER.warning("Keranjang kosong")
            return
        self.payment_processor.process(total)
        LOGGER.info("Total Bayar: Rp%.0f", total)
        self.cart = ShoppingCart()


if __name__ == "__main__":
    repo = ProductRepository()
    payment = DebitCardPayment()
    app = PosApp(repo, payment)

    while True:
        print("\n1. Lihat Produk\n2. Tambah\n3. Checkout\n4. Keluar")
        pilih = input("Pilih: ")
        if pilih == "1":
            app._display_menu()
        elif pilih == "2":
            app._handle_add_item()
        elif pilih == "3":
            app._handle_checkout()
        elif pilih == "4":
            break
        else:
            LOGGER.warning("Pilihan tidak valid")
