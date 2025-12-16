# main_app.py
# main_app.py
import logging
from repostories import ProductRepository
from service import IPaymentProcessor, ShoppingCart, CashPayment # Ini sudah benar
from models import Product 
# ... sisa kode
LOGGER = logging.getLogger('MAIN_APP')

class PosApp:
    """Kelas Orchestrator (Aplikasi Utama). Hanya mengkoordinasi flow dan menerapkan DI."""
    def __init__(
        self,
        repository: ProductRepository,
        payment_processor: IPaymentProcessor
    ):
        self.repository = repository
        self.payment_processor = payment_processor
        self.cart = ShoppingCart()
        LOGGER.info("POS Application Initialized.")

    def _print_receipt(self):
        LOGGER.info(f"\n--- STRUK PEMBELIAN ---")
        for item in self.cart.get_items():
            LOGGER.info(f"[{item.product.name}] x{item.quantity} = Rp{item.subtotal:,.0f}")
        LOGGER.info(f"------------------------------------")
        LOGGER.info(f"TOTAL AKHIR: Rp{self.cart.total_price:,.0f}")
        LOGGER.info(f"------------------------------------")

    def display_menu(self):
        LOGGER.info(f"\n--- DAFTAR PRODUK ---")
        for p in self.repository.get_all():
            LOGGER.info(f"[{p.id}] {p.name} - Rp{p.price:,.0f}")

    def handle_add_item(self):
        product_id = input("Masukkan ID Produk: ").strip().upper()
        product: Product | None = self.repository.get_by_id(product_id)

        if not product:
            LOGGER.warning("Produk tidak ditemukan.")
            return

        try:
            quantity_str = input("Jumlah (default 1): ") or "1"
            quantity = int(quantity_str)
            if quantity <= 0:
                raise ValueError
            self.cart.add_item(product, quantity)
        except ValueError:
            LOGGER.error("Jumlah tidak valid.")

    def _handle_checkout(self):
        total = self.cart.total_price
        if total == 0:
            LOGGER.warning("Keranjang kosong.")
            return

        LOGGER.info(f"\nTotal Belanja: Rp{total:,.0f}")
        success = self.payment_processor.process(total)

        if success:
            LOGGER.info("TRANSAKSI BERHASIL.")
            self._print_receipt()
            self.cart = ShoppingCart() # Reset cart
        else:
            LOGGER.error("TRANSAKSI GAGAL.")

# --- TITIK MASUK UTAMA (Orchestration) ---
if __name__ == "__main__":
    # Setup logging awal
    logging.basicConfig(level=logging.INFO, format='%(name)s - %(levelname)s - %(message)s')
    
    # 1. Instantiate Lapisan Data
    repo = ProductRepository()

    # 2. Instantiate Service (Implementasi Konkret)
    payment_method = CashPayment()

    # 3. Inject Dependencies ke Aplikasi Utama
    app = PosApp(repository=repo, payment_processor=payment_method)

    # Tambahkan loop CLI sederhana untuk interaksi
    while True:
        print("\nMenu:")
        print("1. Tampilkan Produk")
        print("2. Tambah ke Keranjang")
        print("3. Checkout")
        print("4. Keluar")
        choice = input("Pilih opsi (1-4): ")

        if choice == "1":
            app.display_menu()
        elif choice == "2":
            app.handle_add_item()
        elif choice == "3":
            app._handle_checkout()
        elif choice == "4":
            LOGGER.info("Aplikasi dihentikan.")
            break
        else:
            LOGGER.warning("Pilihan tidak valid.")