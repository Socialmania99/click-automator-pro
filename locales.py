"""Dashboard labels. File formats, key names and numeric units are language independent."""

LANGUAGES = (
    "English",
    "简体中文",
    "Español",
    "Français",
    "Português (Brasil)",
    "Polski",
    "Русский",
    "Bahasa Indonesia",
)
# One row per control, in the language order above.
_ROWS = """
Single click|单点点击|Clic simple|Clic simple|Clique simples|Pojedynczy punkt|Одна точка|Klik tunggal
Multi-target|多点点击|Varios puntos|Points multiples|Vários pontos|Wiele punktów|Несколько точек|Beberapa titik
Recorder|录制器|Grabadora|Enregistreur|Gravador|Rejestrator|Запись|Perekam
Settings|设置|Ajustes|Réglages|Configurações|Ustawienia|Настройки|Pengaturan
Start / stop|开始 / 停止|Iniciar / parar|Démarrer / arrêter|Iniciar / parar|Start / stop|Пуск / стоп|Mulai / berhenti
Start|开始|Iniciar|Démarrer|Iniciar|Start|Запуск|Mulai
Stop|停止|Parar|Arrêter|Parar|Stop|Стоп|Berhenti
Pointer position|指针位置|Posición del puntero|Position du pointeur|Posição do ponteiro|Pozycja kursora|Положение курсора|Posisi kursor
Follow cursor|跟随光标|Seguir cursor|Suivre le curseur|Seguir cursor|Śledź kursor|За курсором|Ikuti kursor
Fixed point|固定位置|Punto fijo|Point fixe|Ponto fixo|Stały punkt|Фиксированная точка|Titik tetap
Pick on screen|在屏幕上选点|Elegir en pantalla|Choisir à l’écran|Escolher na tela|Wskaż na ekranie|Выбрать на экране|Pilih di layar
Click settings|点击设置|Ajustes de clic|Réglages du clic|Ajustes de clique|Ustawienia kliknięć|Параметры щелчка|Pengaturan klik
Button|鼠标按键|Botón|Bouton|Botão|Przycisk|Кнопка|Tombol
Action|点击方式|Acción|Action|Ação|Akcja|Действие|Tindakan
Interval (ms)|间隔 (ms)|Intervalo (ms)|Intervalle (ms)|Intervalo (ms)|Odstęp (ms)|Интервал (мс)|Interval (ms)
Hold (ms)|长按 (ms)|Pulsación (ms)|Maintien (ms)|Pressão (ms)|Przytrzymanie (ms)|Удержание (мс)|Tahan (ms)
Random offsets|随机偏移|Variación aleatoria|Variations aléatoires|Variação aleatória|Losowe odchylenia|Случайный разброс|Variasi acak
Position ± px|位置 ± px|Posición ± px|Position ± px|Posição ± px|Pozycja ± px|Позиция ± пикс.|Posisi ± px
Interval ± ms|间隔 ± ms|Intervalo ± ms|Intervalle ± ms|Intervalo ± ms|Odstęp ± ms|Интервал ± мс|Interval ± ms
Run limits|运行限制|Límites|Limites d’exécution|Limites de execução|Limity pracy|Ограничения запуска|Batas proses
Repeat|重复|Repetición|Répétition|Repetição|Powtarzanie|Повтор|Ulangi
Count|指定次数|Por cantidad|Par nombre|Por contagem|Liczba cykli|По количеству|Jumlah
Duration|指定时长|Por duración|Par durée|Por duração|Czas trwania|По времени|Durasi
Continuous|持续运行|Continuo|En continu|Contínuo|Bez końca|Непрерывно|Terus-menerus
Cycles|循环次数|Ciclos|Cycles|Ciclos|Cykle|Циклы|Siklus
Duration (s)|时长 (s)|Duración (s)|Durée (s)|Duração (s)|Czas (s)|Время (с)|Durasi (d)
left|左键|Izquierdo|Gauche|Esquerdo|Lewy|Левая|Kiri
right|右键|Derecho|Droit|Direito|Prawy|Правая|Kanan
middle|中键|Central|Milieu|Central|Środkowy|Средняя|Tengah
single|单击|Simple|Simple|Simples|Pojedyncze|Одинарный|Sekali
double|双击|Doble|Double|Duplo|Podwójne|Двойной|Ganda
hold|长按|Mantener|Maintenir|Segurar|Przytrzymaj|Удержание|Tahan
Point|坐标|Punto|Point|Ponto|Punkt|Точка|Titik
Add|添加|Añadir|Ajouter|Adicionar|Dodaj|Добавить|Tambah
Import|导入|Importar|Importer|Importar|Importuj|Импорт|Impor
Export|导出|Exportar|Exporter|Exportar|Eksportuj|Экспорт|Ekspor
Offsets|偏移|Variaciones|Variations|Variações|Odchylenia|Разброс|Variasi
Edit|编辑|Editar|Modifier|Editar|Edytuj|Изменить|Edit
Up|上移|Subir|Monter|Subir|W górę|Выше|Naik
Down|下移|Bajar|Descendre|Descer|W dół|Ниже|Turun
Remove|移除|Quitar|Retirer|Remover|Usuń|Удалить|Hapus
Add target|添加目标|Añadir punto|Ajouter un point|Adicionar ponto|Dodaj punkt|Добавить точку|Tambah titik
Edit target|编辑目标|Editar punto|Modifier le point|Editar ponto|Edytuj punkt|Изменить точку|Edit titik
Undo|撤销|Deshacer|Annuler le point|Desfazer|Cofnij|Отменить точку|Urungkan
Use points|使用选点|Usar puntos|Valider les points|Usar pontos|Użyj punktów|Применить точки|Gunakan titik
Selected|已选择|Elegido|Sélection|Selecionado|Wybrano|Выбрано|Dipilih
Click to place • Wheel to zoom • Right-drag to pan|点击选点 • 滚轮缩放 • 右键拖动平移|Clic para marcar • Rueda para ampliar • Arrastre derecho para mover|Clic pour placer • Molette pour zoomer • Glisser avec le bouton droit|Clique para marcar • Roda para ampliar • Arraste com o botão direito|Kliknij, aby dodać • Kółko przybliża • Prawy przycisk przesuwa|Щелчок — точка • Колесо — масштаб • Правая кнопка — сдвиг|Klik untuk menandai • Roda untuk zum • Seret kanan untuk geser
Save|保存|Guardar|Enregistrer|Salvar|Zapisz|Сохранить|Simpan
Cancel|取消|Cancelar|Annuler|Cancelar|Anuluj|Отмена|Batal
Record|开始录制|Grabar|Enregistrer|Gravar|Nagrywaj|Записать|Rekam
Open|打开|Abrir|Ouvrir|Abrir|Otwórz|Открыть|Buka
Save as|另存为|Guardar como|Enregistrer sous|Salvar como|Zapisz jako|Сохранить как|Simpan sebagai
Recent recordings|最近的录制|Grabaciones recientes|Enregistrements récents|Gravações recentes|Ostatnie nagrania|Недавние записи|Rekaman terbaru
Untitled recording|未命名录制|Grabación sin título|Enregistrement sans titre|Gravação sem título|Nagranie bez nazwy|Безымянная запись|Rekaman tanpa nama
Event|事件|Evento|Événement|Evento|Zdarzenie|Событие|Peristiwa
Input|输入|Entrada|Entrée|Entrada|Wejście|Ввод|Masukan
Delay (ms)|延迟 (ms)|Demora (ms)|Délai (ms)|Atraso (ms)|Opóźnienie (ms)|Задержка (мс)|Jeda (ms)
Playback|回放|Reproducción|Lecture|Reprodução|Odtwarzanie|Воспроизведение|Pemutaran
Speed (×)|速度 (×)|Velocidad (×)|Vitesse (×)|Velocidade (×)|Prędkość (×)|Скорость (×)|Kecepatan (×)
Play recording|播放录制|Reproducir|Lire|Reproduzir|Odtwórz|Воспроизвести|Putar rekaman
Global shortcuts|全局快捷键|Atajos globales|Raccourcis globaux|Atalhos globais|Skróty globalne|Глобальные клавиши|Pintasan global
Dashboard|控制面板|Panel|Tableau de bord|Painel|Panel|Панель|Dasbor
Language|语言|Idioma|Langue|Idioma|Język|Язык|Bahasa
Start delay (s)|启动延迟 (s)|Demora inicial (s)|Délai initial (s)|Atraso inicial (s)|Zwłoka startu (s)|Задержка пуска (с)|Jeda mulai (d)
Minimize when starting|启动时最小化|Minimizar al iniciar|Réduire au démarrage|Minimizar ao iniciar|Minimalizuj przy starcie|Сворачивать при запуске|Minimalkan saat mulai
Keep dashboard on top|面板置顶|Mantener encima|Garder au premier plan|Manter painel no topo|Panel zawsze na wierzchu|Поверх других окон|Selalu di atas
Recording|录制|Grabación|Enregistrement|Gravação|Nagrywanie|Запись|Perekaman
Include keyboard input|录制键盘输入|Incluir el teclado|Inclure le clavier|Incluir teclado|Nagrywaj klawiaturę|Записывать клавиатуру|Sertakan papan ketik
Include mouse movement|录制鼠标移动|Incluir movimiento del ratón|Inclure les mouvements de souris|Incluir movimento do mouse|Nagrywaj ruch myszy|Записывать движение мыши|Sertakan gerakan tetikus
Save settings|保存设置|Guardar ajustes|Enregistrer les réglages|Salvar configurações|Zapisz ustawienia|Сохранить настройки|Simpan pengaturan
Idle|空闲|Inactivo|Inactif|Ocioso|Bezczynny|Ожидание|Siaga
Ready|就绪|Listo|Prêt|Pronto|Gotowy|Готово|Siap
Starting|准备中|Iniciando|Démarrage|Iniciando|Rozruch|Подготовка|Memulai
Running|运行中|En curso|En cours|Em execução|W toku|Выполняется|Berjalan
Stopping|正在停止|Parando|Arrêt en cours|Parando|Zatrzymywanie|Остановка|Menghentikan
Stopped|已停止|Detenido|Arrêté|Parado|Zatrzymano|Остановлено|Dihentikan
Finished|已完成|Completado|Terminé|Concluído|Ukończono|Завершено|Selesai
Failed|失败|Falló|Échec|Falhou|Błąd|Сбой|Gagal
Recorded|已录制|Grabado|Enregistré|Gravado|Nagrano|Записано|Direkam
Recording stopped|录制已停止|Grabación detenida|Enregistrement arrêté|Gravação parada|Zakończono nagrywanie|Запись остановлена|Perekaman dihentikan
Settings saved|设置已保存|Ajustes guardados|Réglages enregistrés|Configurações salvas|Zapisano ustawienia|Настройки сохранены|Pengaturan disimpan
move|移动|Movimiento|Mouvement|Movimento|Ruch|Движение|Gerak
down|鼠标按下|Pulsar ratón|Appui souris|Pressionar mouse|Wciśnij mysz|Нажатие мыши|Tekan tetikus
up|鼠标松开|Soltar ratón|Relâchement souris|Soltar mouse|Zwolnij mysz|Отпускание мыши|Lepas tetikus
wheel|滚轮|Rueda|Molette|Roda|Kółko|Колесо|Roda
key_down|按键按下|Pulsar tecla|Appui touche|Pressionar tecla|Wciśnij klawisz|Нажатие клавиши|Tekan tombol
key_up|按键松开|Soltar tecla|Relâcher touche|Soltar tecla|Zwolnij klawisz|Отпускание клавиши|Lepas tombol
tap_key|击键|Tecla|Touche|Tecla|Klawisz|Клавиша|Ketuk tombol
tap_text|输入字符|Carácter|Caractère|Caractere|Znak|Символ|Karakter
click|点击|Clic|Clic|Clique|Klik|Щелчок|Klik
Select a row first.|请先选择一行。|Seleccione una fila.|Sélectionnez une ligne.|Selecione uma linha.|Wybierz wiersz.|Выберите строку.|Pilih baris dahulu.
Replace the current targets?|替换当前目标吗？|¿Reemplazar los puntos actuales?|Remplacer les points actuels ?|Substituir os pontos atuais?|Zastąpić bieżące punkty?|Заменить текущие точки?|Ganti titik saat ini?
Save the edited recording first?|先保存当前录制吗？|¿Guardar primero la grabación editada?|Enregistrer d’abord les modifications ?|Salvar primeiro a gravação editada?|Najpierw zapisać zmienione nagranie?|Сначала сохранить изменения?|Simpan dahulu rekaman yang diubah?
Record some steps first.|请先录制操作。|Grabe algunos pasos primero.|Enregistrez d’abord des étapes.|Grave algumas etapas primeiro.|Najpierw nagraj kroki.|Сначала запишите действия.|Rekam langkah dahulu.
Add a target first.|请先添加目标。|Añada un punto primero.|Ajoutez d’abord un point.|Adicione um ponto primeiro.|Najpierw dodaj punkt.|Сначала добавьте точку.|Tambahkan titik dahulu.
Choose available shortcuts in Settings.|请在设置中选择可用快捷键。|Elija atajos disponibles en Ajustes.|Choisissez des raccourcis disponibles dans les réglages.|Escolha atalhos disponíveis nas configurações.|Wybierz dostępne skróty w ustawieniach.|Выберите доступные сочетания в настройках.|Pilih pintasan yang tersedia di Pengaturan.
Examples: F8, Ctrl+X, Ctrl+Shift+F7|示例：F8、Ctrl+X、Ctrl+Shift+F7|Ejemplos: F8, Ctrl+X, Ctrl+Shift+F7|Exemples : F8, Ctrl+X, Ctrl+Shift+F7|Exemplos: F8, Ctrl+X, Ctrl+Shift+F7|Przykłady: F8, Ctrl+X, Ctrl+Shift+F7|Примеры: F8, Ctrl+X, Ctrl+Shift+F7|Contoh: F8, Ctrl+X, Ctrl+Shift+F7
Configure|配置|Configurar|Configurer|Configurar|Konfiguruj|Настройка|Konfigurasi
Recent runs|运行历史|Ejecuciones recientes|Exécutions récentes|Execuções recentes|Ostatnie przebiegi|История запусков|Riwayat proses
Record & playback|录制与回放|Grabar y reproducir|Enregistrer et lire|Gravar e reproduzir|Nagrywanie i odtwarzanie|Запись и повтор|Rekam dan putar
Help|帮助|Ayuda|Aide|Ajuda|Pomoc|Справка|Bantuan
Click interval|点击间隔|Intervalo de clic|Intervalle de clic|Intervalo de clique|Odstęp kliknięć|Интервал щелчков|Interval klik
Time between clicks|两次点击之间的时间|Tiempo entre clics|Temps entre deux clics|Tempo entre cliques|Czas między kliknięciami|Время между щелчками|Waktu antarklik
Random offset|随机偏移|Variación aleatoria|Variation aléatoire|Variação aleatória|Losowe odchylenie|Случайный разброс|Variasi acak
When to end the run|选择运行结束条件|Cuándo terminar|Quand terminer|Quando encerrar|Kiedy zakończyć|Когда закончить|Kapan berhenti
Until stopped|直到手动停止|Hasta detener|Jusqu’à l’arrêt|Até parar|Do zatrzymania|До остановки|Hingga dihentikan
Stop after|在此时间后停止|Detener tras|Arrêter après|Parar após|Zatrzymaj po|Остановить через|Berhenti setelah
Click options|点击选项|Opciones de clic|Options du clic|Opções de clique|Opcje kliknięć|Параметры щелчка|Opsi klik
Cursor position|光标位置|Posición del cursor|Position du curseur|Posição do cursor|Pozycja kursora|Положение курсора|Posisi kursor
Started|开始时间|Inicio|Début|Início|Początek|Начало|Mulai
Result|结果|Resultado|Résultat|Resultado|Wynik|Результат|Hasil
Details|详情|Detalles|Détails|Detalhes|Szczegóły|Подробности|Rincian
Clear history|清空历史|Borrar historial|Effacer l’historique|Limpar histórico|Wyczyść historię|Очистить историю|Hapus riwayat
Clear the history for this mode?|清除此模式的运行历史吗？|¿Borrar el historial de este modo?|Effacer l’historique de ce mode ?|Limpar o histórico deste modo?|Wyczyścić historię tego trybu?|Очистить историю этого режима?|Hapus riwayat mode ini?
Point sequence|点位序列|Secuencia de puntos|Séquence de points|Sequência de pontos|Kolejność punktów|Порядок точек|Urutan titik
points|个点|puntos|points|pontos|punktów|точек|titik
Restore defaults|恢复默认值|Restablecer valores|Réglages par défaut|Restaurar padrões|Przywróć domyślne|Сбросить настройки|Pulihkan bawaan
Set the timing, action and position of each click.|设置每次点击的时间、操作和位置。|Defina el tiempo, la acción y la posición de cada clic.|Réglez le délai, l’action et la position de chaque clic.|Defina o tempo, a ação e a posição de cada clique.|Ustaw czas, akcję i pozycję kliknięcia.|Настройте время, действие и положение каждого щелчка.|Atur waktu, tindakan, dan posisi setiap klik.
Click a sequence of desktop positions in order.|按顺序点击桌面上的多个位置。|Haga clic en puntos del escritorio en orden.|Cliquez sur les points du bureau dans l’ordre.|Clique nos pontos da área de trabalho em ordem.|Klikaj kolejno punkty na pulpicie.|Щёлкайте по точкам рабочего стола по порядку.|Klik titik desktop secara berurutan.
Capture mouse and keyboard actions for playback.|录制鼠标和键盘操作以供回放。|Grabe el teclado y el ratón para reproducirlos.|Enregistrez les actions du clavier et de la souris.|Grave ações do mouse e do teclado para reproduzi-las.|Nagrywaj ruchy myszy i klawisze do odtworzenia.|Записывайте действия мыши и клавиатуры для повтора.|Rekam tindakan tetikus dan papan ketik untuk diputar.
Manage shortcuts, window behavior and language.|管理快捷键、窗口行为和语言。|Gestione atajos, ventana e idioma.|Gérez les raccourcis, la fenêtre et la langue.|Gerencie atalhos, janela e idioma.|Zarządzaj skrótami, oknem i językiem.|Управляйте сочетаниями клавиш, окном и языком.|Kelola pintasan, jendela, dan bahasa.
Controls and shortcuts for desktop automation.|桌面自动化的控件和快捷键。|Controles y atajos para automatizar el escritorio.|Commandes et raccourcis pour automatiser le bureau.|Controles e atalhos para automação.|Sterowanie i skróty automatyzacji.|Управление и сочетания клавиш для автоматизации.|Kontrol dan pintasan untuk automasi desktop.
Click the map to add a desktop point.|点击地图添加桌面点位。|Pulse el mapa para añadir un punto.|Cliquez sur la carte pour ajouter un point.|Clique no mapa para adicionar um ponto.|Kliknij mapę, aby dodać punkt.|Щёлкните на карте, чтобы добавить точку.|Klik peta untuk menambahkan titik.
Completed and stopped runs will appear here.|已完成和已停止的运行会显示在此处。|Aquí aparecerán las ejecuciones terminadas.|Les exécutions terminées apparaîtront ici.|As execuções encerradas aparecerão aqui.|Tutaj pojawią się zakończone przebiegi.|Здесь появятся завершённые запуски.|Proses yang selesai akan muncul di sini.
View|视图|Vista|Vue|Exibição|Widok|Вид|Tampilan
Rotate window|旋转窗口|Girar ventana|Pivoter la fenêtre|Girar janela|Obróć okno|Повернуть окно|Putar jendela
Portrait|纵向|Vertical|Portrait|Retrato|Pionowo|Портретный|Potret
Landscape|横向|Horizontal|Paysage|Paisagem|Poziomo|Альбомный|Lanskap
Desktop|桌面|Escritorio|Bureau|Área de trabalho|Pulpit|Рабочий стол|Desktop
steps|步|pasos|étapes|etapas|kroków|шагов|langkah
cycles|轮|ciclos|cycles|ciclos|cykli|циклов|siklus
"""
_TABLE = {
    row[0]: dict(zip(LANGUAGES, row, strict=True))
    for line in _ROWS.strip().splitlines()
    if (row := line.split("|"))
}


def translate(language, text):
    if language == "English":
        return {
            "key_down": "Key down",
            "key_up": "Key up",
            "tap_key": "Key tap",
            "tap_text": "Character",
            "down": "Mouse down",
            "up": "Mouse up",
            "wheel": "Scroll",
            "move": "Move",
            "click": "Click",
        }.get(text, text)
    return _TABLE.get(text, {}).get(language, text)
