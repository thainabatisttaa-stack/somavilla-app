from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.storage.jsonstore import JsonStore
from kivy.utils import get_color_from_hex
from kivy.core.window import Window

# Visual Premium: Fundo Preto
Window.clearcolor = get_color_from_hex('#000000')

class SomavillaApp(App):
    def build(self):
        # Banco de dados v2
        self.store = JsonStore('gestao_somavilla_v2.json')
        if not self.store.exists('financeiro'):
            self.store.put('financeiro', diario=0.0, mensal=0.0, cortes=0, barbas=0, sobrs=0, u_valor=0.0, u_tipo='')

        self.layout_principal = BoxLayout(orientation='vertical', padding=20, spacing=10)

        # --- CABEÇALHO ---
        self.layout_principal.add_widget(Label(
            text="SOMAVILLA BARBEARIA",
            font_size='22sp', bold=True, color=get_color_from_hex('#D4AF37'),
            size_hint_y=0.1
        ))

        # --- PAINEL DE FATURAMENTO ---
        cards = BoxLayout(orientation='vertical', size_hint_y=0.22)
        self.label_diario = Label(text="HOJE: R$ 0.00", font_size='35sp', bold=True, color=(1, 1, 1, 1))
        self.label_mensal = Label(text="NO MÊS: R$ 0.00", font_size='20sp', color=get_color_from_hex('#D4AF37'))
        
        cards.add_widget(self.label_diario)
        cards.add_widget(self.label_mensal)
        self.layout_principal.add_widget(cards)

        # --- BOTÃO APAGAR ÚLTIMO ---
        self.btn_apagar = Button(
            text="APAGAR ÚLTIMO", size_hint_y=0.08, background_color=(0.4, 0.1, 0.1, 1),
            color=(1,1,1,1), bold=True
        )
        self.btn_apagar.bind(on_release=self.apagar_ultimo)
        self.layout_principal.add_widget(self.btn_apagar)

        # --- CONTADORES ---
        self.label_stats = Label(text="", color=(0.6, 0.6, 0.6, 1), size_hint_y=0.05)
        self.layout_principal.add_widget(self.label_stats)
        self.atualizar_interface()

        # --- BOTÕES DE SERVIÇO ---
        def add_btn(txt, valor, tipo):
            btn = Button(
                text=txt, size_hint_y=0.25, font_size='20sp', bold=True,
                background_normal='', background_color=get_color_from_hex('#D4AF37'),
                color=(0,0,0,1)
            )
            btn.bind(on_release=lambda x: self.registrar_venda(valor, tipo))
            return btn

        self.layout_principal.add_widget(add_btn("Cabelo - R$ 35", 35, 'cortes'))
        self.layout_principal.add_widget(add_btn("Barba - R$ 25", 25, 'barbas'))
        self.layout_principal.add_widget(add_btn("Sobrancelha - R$ 10", 10, 'sobrs'))

        # ✅ NOVO BOTÃO ADICIONAL
        self.layout_principal.add_widget(add_btn("Adicional - R$ 5", 5, 'adicional'))

        # --- CONTROLES ---
        controles = BoxLayout(size_hint_y=0.12, spacing=10)

        btn_zerar_dia = Button(text="ZERAR DIA", background_color=(0.2, 0.2, 0.2, 1))
        btn_zerar_dia.bind(on_release=lambda x: self.confirmar_reset("DIA"))
        
        btn_zerar_mes = Button(text="ZERAR MÊS", background_color=(0.3, 0, 0, 1))
        btn_zerar_mes.bind(on_release=lambda x: self.confirmar_reset("MÊS"))

        controles.add_widget(btn_zerar_dia)
        controles.add_widget(btn_zerar_mes)
        self.layout_principal.add_widget(controles)

        return self.layout_principal

    def atualizar_interface(self):
        dados = self.store.get('financeiro')
        self.label_diario.text = f"HOJE: R$ {dados['diario']:.2f}"
        self.label_mensal.text = f"NO MÊS: R$ {dados['mensal']:.2f}"
        self.label_stats.text = f"Cortes: {dados['cortes']} | Barbas: {dados['barbas']} | Sobr.: {dados['sobrs']}"

    def registrar_venda(self, valor, tipo):
        dados = self.store.get('financeiro')
        self.store.put('financeiro',
            diario=dados['diario'] + valor,
            mensal=dados['mensal'] + valor,
            cortes=dados['cortes'] + (1 if tipo == 'cortes' else 0),
            barbas=dados['barbas'] + (1 if tipo == 'barbas' else 0),
            sobrs=dados['sobrs'] + (1 if tipo == 'sobrs' else 0),
            u_valor=float(valor), u_tipo=tipo
        )
        self.atualizar_interface()

    def apagar_ultimo(self, instance):
        dados = self.store.get('financeiro')
        u_v, u_t = dados['u_valor'], dados['u_tipo']
        if u_v > 0:
            self.store.put('financeiro',
                diario=max(0, dados['diario'] - u_v),
                mensal=max(0, dados['mensal'] - u_v),
                cortes=max(0, dados['cortes'] - (1 if u_t == 'cortes' else 0)),
                barbas=max(0, dados['barbas'] - (1 if u_t == 'barbas' else 0)),
                sobrs=max(0, dados['sobrs'] - (1 if u_t == 'sobrs' else 0)),
                u_valor=0.0, u_tipo=''
            )
            self.atualizar_interface()

    def confirmar_reset(self, tipo):
        layout = BoxLayout(orientation='vertical', padding=20, spacing=10)
        layout.add_widget(Label(text=f"Zerar faturamento do {tipo}?"))

        btns = BoxLayout(spacing=10)
        btn_s = Button(text="SIM", background_color=(0, 0.6, 0, 1))
        btn_n = Button(text="NÃO", background_color=(0.6, 0, 0, 1))

        btns.add_widget(btn_s)
        btns.add_widget(btn_n)
        layout.add_widget(btns)

        popup = Popup(title="Confirmação", content=layout, size_hint=(0.8, 0.3))
        
        def resetar_final(instance):
            dados = self.store.get('financeiro')
            if tipo == "DIA":
                self.store.put('financeiro',
                    diario=0.0,
                    mensal=dados['mensal'],
                    cortes=dados['cortes'],
                    barbas=dados['barbas'],
                    sobrs=dados['sobrs'],
                    u_valor=0.0,
                    u_tipo=''
                )
            else:
                self.store.put('financeiro',
                    diario=0.0,
                    mensal=0.0,
                    cortes=0,
                    barbas=0,
                    sobrs=0,
                    u_valor=0.0,
                    u_tipo=''
                )

            self.atualizar_interface()
            popup.dismiss()

        btn_s.bind(on_release=resetar_final)
        btn_n.bind(on_release=popup.dismiss)

        popup.open()

if __name__ == '__main__':
    SomavillaApp().run()