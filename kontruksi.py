import toga
from toga.style import Pack
from toga.style.pack import COLUMN, ROW
from pony.orm import db_session, select
from datetime import date
from pony.orm import Database, Required, PrimaryKey, Optional, Set

# Database setup
db = Database()
db.bind(provider='sqlite', filename='sewa_kendaraan.db', create_db=True)

# Definisi Model Database
class Perawat(db.Entity):
    id = PrimaryKey(int, auto=True)
    nama = Required(str)
    spesialisasi = Optional(str)
    nomor_telepon = Optional(str)
    pasien = Set('Pasien')

class Pasien(db.Entity):
    id = PrimaryKey(int, auto=True)
    nama = Required(str)
    umur = Required(int)
    jenis_kelamin = Required(str)
    alamat = Optional(str)
    perawat = Required(Perawat)
    catatan_medis = Set('CatatanMedis')

class CatatanMedis(db.Entity):
    id = PrimaryKey(int, auto=True)
    tanggal = Required(date)
    diagnosis = Required(str)
    perawatan = Required(str)
    pasien = Required(Pasien)

db.generate_mapping(create_tables=True)

# Updated Sewa Kendaraan App
class SewaKendaraanApp(toga.App):
    def startup(self):
        self.show_login()

    def show_login(self):
        self.login_box = toga.Box(style=Pack(direction=COLUMN, padding=20, alignment='center'))

        welcome_label = toga.Label('Selamat datang di Aplikasi Sewa Kendaraan', style=Pack(padding=(0, 0), font_size=24, font_weight='bold', alignment='center'))
        instruction_label = toga.Label('Silahkan login untuk melanjutkan', style=Pack(padding=(0, 10), font_size=14, alignment='center'))

        self.login_box.add(welcome_label)
        self.login_box.add(instruction_label)

        self.login_box.add(toga.Label('Username:', style=Pack(padding=(10, 5))))
        self.username_input = toga.TextInput(style=Pack(padding=(5, 5, 15), width=250))
        self.login_box.add(self.username_input)

        self.login_box.add(toga.Label('Password:', style=Pack(padding=(10, 5))))
        self.password_input = toga.PasswordInput(style=Pack(padding=(5, 5, 20), width=250))
        self.login_box.add(self.password_input)

        self.login_button = toga.Button(
            'Login',
            on_press=self.handle_login,
            style=Pack(padding=(10, 5), background_color='#4CAF50', color='white', width=250)
        )
        self.login_box.add(self.login_button)

        self.main_window = toga.MainWindow(title=self.formal_name)
        self.main_window.content = self.login_box
        self.main_window.show()

    def handle_login(self, widget):
        username = self.username_input.value
        password = self.password_input.value

        if username == 'admin' and password == 'admin123':
            self.show_main_interface()
        else:
            self.main_window.info_dialog('Login Failed', 'Invalid username or password.')

    def show_main_interface(self):
        self.content_box = toga.Box(style=Pack(direction=COLUMN, padding=20, flex=1))

        self.tab_selector = toga.Selection(
            items=["Data Keken", "Data Kenkons", "Data Pelanggan"],
            on_select=self.switch_tab,
            style=Pack(padding=10, width=300, font_size=16)
        )
        self.content_box.add(self.tab_selector)

        self.data_keken_box = self.create_data_keken_box()
        self.data_kenkons_box = self.create_data_kenkons_box()
        self.data_pelanggan_box = self.create_data_pelanggan_box()

        self.content_box.add(self.data_keken_box)

        self.main_window.content = self.content_box
        self.main_window.show()

    def switch_tab(self, widget):
        selected_tab = self.tab_selector.value
        self.content_box.remove(self.content_box.children[1])

        if selected_tab == "Data Keken":
            self.content_box.add(self.data_keken_box)
        elif selected_tab == "Data Kenkons":
            self.content_box.add(self.data_kenkons_box)
        elif selected_tab == "Data Pelanggan":
            self.content_box.add(self.data_pelanggan_box)

    # Create Data Keken Box
    def create_data_keken_box(self):
        box = toga.Box(style=Pack(direction=COLUMN, padding=10, flex=1))

        self.keken_search_input = toga.TextInput(placeholder='Cari kelas...', style=Pack(flex=1, padding=5))
        self.keken_search_button = toga.Button('Search', on_press=self.search_keken, style=Pack(padding=5, background_color='orange', color='white'))
        
        search_box = toga.Box(style=Pack(direction=ROW))
        search_box.add(self.keken_search_input)
        search_box.add(self.keken_search_button)
        box.add(search_box)

        self.keken_name_input = toga.TextInput(placeholder='Nama Kelas', style=Pack(flex=1, padding=5))
        self.harga_per_hari_input = toga.TextInput(placeholder='Harga Per Hari', style=Pack(flex=1, padding=5))
        self.durasi_maksimal_input = toga.TextInput(placeholder='Durasi Maksimal (Hari)', style=Pack(flex=1, padding=5))

        add_keken_button = toga.Button(
            'Add Keken',
            on_press=self.add_keken,
            style=Pack(padding=5, background_color='green', color='white')
        )

        self.keken_table = toga.Table(
            headings=['ID', 'Nama Kelas', 'Harga Per Hari', 'Durasi Maksimal'],
            style=Pack(flex=1),
            on_select=self.select_keken
        )

        box.add(toga.Box(children=[self.keken_name_input, self.harga_per_hari_input, self.durasi_maksimal_input], style=Pack(direction=ROW, padding=5)))
        box.add(add_keken_button)
        box.add(self.keken_table)

        self.refresh_keken_table()
        return box

    # Create Data Kenkons Box
    def create_data_kenkons_box(self):
        box = toga.Box(style=Pack(direction=COLUMN, padding=10, flex=1))

        self.kenkons_search_input = toga.TextInput(placeholder='Cari kendaraan...', style=Pack(flex=1, padding=5))
        self.kenkons_search_button = toga.Button('Search', on_press=self.search_kenkons, style=Pack(padding=5, background_color='orange', color='white'))

        search_box = toga.Box(style=Pack(direction=ROW))
        search_box.add(self.kenkons_search_input)
        search_box.add(self.kenkons_search_button)
        box.add(search_box)

        self.pelanggan_id_input = toga.TextInput(placeholder='ID Pelanggan', style=Pack(flex=1, padding=5))
        self.keken_id_input = toga.TextInput(placeholder='ID Keken', style=Pack(flex=1, padding=5))
        self.jenis_kendaraan_input = toga.TextInput(placeholder='Jenis Kendaraan', style=Pack(flex=1, padding=5))
        self.jumlah_kendaraan_input = toga.TextInput(placeholder='Jumlah Kendaraan', style=Pack(flex=1, padding=5))
        self.tgl_sewa_input = toga.TextInput(placeholder='Tanggal Sewa (YYYY-MM-DD)', style=Pack(flex=1, padding=5))
        self.batas_sewa_input = toga.TextInput(placeholder='Batas Sewa (YYYY-MM-DD)', style=Pack(flex=1, padding=5))

        add_kenkons_button = toga.Button(
            'Add Kenkons',
            on_press=self.add_kenkons,
            style=Pack(padding=5, background_color='green', color='white')
        )

        self.kenkons_table = toga.Table(
            headings=['ID', 'Nama Penyewa', 'Jenis Kendaraan', 'Jumlah Kendaraan', 'Tanggal Sewa', 'Batas Sewa', 'ID Pelanggan', 'ID Keken'],
            style=Pack(flex=1),
            on_select=self.select_kenkons
        )

        box.add(toga.Box(children=[self.pelanggan_id_input, self.keken_id_input, self.jenis_kendaraan_input, self.jumlah_kendaraan_input, self.tgl_sewa_input, self.batas_sewa_input], style=Pack(direction=ROW, padding=5)))
        box.add(add_kenkons_button)
        box.add(self.kenkons_table)

        self.refresh_kenkons_table()
        return box

    # Create Data Pelanggan Box
    def create_data_pelanggan_box(self):
        box = toga.Box(style=Pack(direction=COLUMN, padding=10, flex=1))

        self.pelanggan_search_input = toga.TextInput(placeholder='Cari pelanggan...', style=Pack(flex=1, padding=5))
        self.pelanggan_search_button = toga.Button('Search', on_press=self.search_pelanggan, style=Pack(padding=5, background_color='orange', color='white'))

        search_box = toga.Box(style=Pack(direction=ROW))
        search_box.add(self.pelanggan_search_input)
        search_box.add(self.pelanggan_search_button)
        box.add(search_box)

        self.nama_pelanggan_input = toga.TextInput(placeholder='Nama Pelanggan', style=Pack(flex=1, padding=5))
        self.email_input = toga.TextInput(placeholder='Email', style=Pack(flex=1, padding=5))
        self.jenis_kelamin_input = toga.TextInput(placeholder='Jenis Kelamin', style=Pack(flex=1, padding=5))
        self.alamat_input = toga.TextInput(placeholder='Alamat', style=Pack(flex=1, padding=5))

        add_pelanggan_button = toga.Button(
            'Add Pelanggan',
            on_press=self.add_pelanggan,
            style=Pack(padding=5, background_color='green', color='white')
        )

        self.pelanggan_table = toga.Table(
            headings=['No HP', 'Nama Pelanggan', 'Jenis Kelamin', 'Email', 'Alamat'],
            style=Pack(flex=1),
            on_select=self.select_pelanggan
        )

        box.add(toga.Box(children=[self.nama_pelanggan_input, self.email_input, self.jenis_kelamin_input, self.alamat_input], style=Pack(direction=ROW, padding=5)))
        box.add(add_pelanggan_button)
        box.add(self.pelanggan_table)

        self.refresh_pelanggan_table()
        return box

    # Database operations for adding data
    @db_session
    def add_keken(self, widget):
        Perawat(nama_kelas=self.keken_name_input.value, harga_per_hari=int(self.harga_per_hari_input.value), durasi_maksimal=int(self.durasi_maksimal_input.value))
        self.refresh_keken_table()

    @db_session
    def add_kenkons(self, widget):
        pelanggan = select(p for p in CatatanMedis if p.no_hp == int(self.pelanggan_id_input.value)).first()
        keken = select(k for k in Perawat if k.id == int(self.keken_id_input.value)).first()
        Pasien(
            nama_penyewa=self.jenis_kendaraan_input.value,
            jenis_kendaraan=self.jenis_kendaraan_input.value,
            jumlah_kendaraan=int(self.jumlah_kendaraan_input.value),
            tgl_sewa=date.fromisoformat(self.tgl_sewa_input.value),
            batas_sewa=date.fromisoformat(self.batas_sewa_input.value),
            pelanggan=pelanggan,
            keken=keken
        )
        self.refresh_kenkons_table()

    @db_session
    def add_pelanggan(self, widget):
        CatatanMedis(
            nama=self.nama_pelanggan_input.value,
            email=self.email_input.value,
            jenis_kelamin=self.jenis_kelamin_input.value,
            alamat=self.alamat_input.value
        )
        self.refresh_pelanggan_table()

    # Searching functions
    @db_session
    def search_keken(self, widget):
        query = self.keken_search_input.value.lower()
        results = [
            [k.id, k.nama_kelas, k.harga_per_hari, k.durasi_maksimal]
            for k in select(k for k in Perawat if query in k.nama_kelas.lower())
        ]
        self.keken_table.data = results

    @db_session
    def search_kenkons(self, widget):
        query = self.kenkons_search_input.value.lower()
        results = [
            [k.id, k.nama_penyewa, k.jenis_kendaraan, k.jumlah_kendaraan, k.tgl_sewa, k.batas_sewa, k.pelanggan.no_hp, k.keken.id]
            for k in select(k for k in Pasien if query in k.nama_penyewa.lower())
        ]
        self.kenkons_table.data = results

    @db_session
    def search_pelanggan(self, widget):
        query = self.pelanggan_search_input.value.lower()
        results = [
            [p.no_hp, p.nama, p.jenis_kelamin, p.email, p.alamat]
            for p in select(p for p in CatatanMedis if query in p.nama.lower())
        ]
        self.pelanggan_table.data = results

    # Refresh table data
    @db_session
    def refresh_keken_table(self):
        self.keken_table.data = [[k.id, k.nama_kelas, k.harga_per_hari, k.durasi_maksimal] for k in select(k for k in Perawat)]

    @db_session
    def refresh_kenkons_table(self):
        self.kenkons_table.data = [[k.id, k.nama_penyewa, k.jenis_kendaraan, k.jumlah_kendaraan, k.tgl_sewa, k.batas_sewa, k.pelanggan.no_hp, k.keken.id] for k in select(k for k in Pasien)]

    @db_session
    def refresh_pelanggan_table(self):
        self.pelanggan_table.data = [[p.no_hp, p.nama, p.jenis_kelamin, p.email, p.alamat] for p in select(p for p in CatatanMedis)]

    # Select handlers (could be expanded for more functionality)
    def select_keken(self, widget, row):
        pass

    def select_kenkons(self, widget, row):
        pass

    def select_pelanggan(self, widget, row):
        pass


if __name__ == '__main__':
    SewaKendaraanApp('Sewa Kendaraan', 'org.beeware.sewakendaraan').main_loop()