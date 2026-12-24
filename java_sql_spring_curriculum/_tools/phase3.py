"""Phase3 の図を作る。出力先: assets/figures/phase3/"""
from svgkit import Svg


def lanes(s, names, top, bottom):
    """やり取りの図の、登場するもの（上の箱）と、下に伸びる点線。names は (中央の x, 名前, 色, 補足, 幅)"""
    for x, name, cls, sub, w in names:
        s.line(x, top + 48, x, bottom, cls='axis', dashed=True, sw=1.2)
        s.box(x - w / 2, top, w, 48, name, cls=cls, sub=sub)


def message(s, x1, x2, y, label, below=(), back=False):
    """x1 から x2 への矢印。上に label、下に below（文字列のリスト）を書く。back は返事（緑の矢印）"""
    d = 6 if x2 > x1 else -6
    s.line(x1 + d, y, x2 - d, y, cls='ln ln-teal' if back else 'ln', arrow=True, sw=1.8)
    left = min(x1, x2) + 20
    s.text(left, y - 13, label, cls='ts tb teal' if back else 'ts tb')
    for i, t in enumerate(below):
        s.text(left, y + 14 + i * 19, t, cls='ts')


def client_server():
    """Day11：クライアントとサーバ"""
    s = Svg(720, 170, 'クライアントとサーバ',
            '左にブラウザ（クライアント）、右にサーバ（Tomcat の上で動く Java のプログラム）。'
            '①ブラウザからサーバへ、リクエスト「このページをください」を送る。②サーバからブラウザへ、レスポンス「HTMLです」を返す。')
    s.box(20, 30, 180, 110, 'ブラウザ', cls='gray', sub='クライアント')
    s.box(500, 30, 206, 110, 'Javaのプログラム', cls='teal', sub='サーバ（Tomcat の上で動く）')
    s.line(208, 66, 492, 66, cls='ln', arrow=True, sw=2)
    s.text(350, 48, '① リクエスト（このページをください）', cls='ts tb', anchor='middle')
    s.line(492, 112, 208, 112, cls='ln ln-teal', arrow=True, sw=2)
    s.text(350, 132, '② レスポンス（HTMLです）', cls='ts tb teal', anchor='middle')
    return s


def session():
    """Day11：Cookie とセッション"""
    s = Svg(720, 380, 'Cookie とセッション',
            '①ブラウザが POST /login でユーザー名とパスワードを送る。②サーバは 302（ログイン成功）を返し、Set-Cookie で JSESSIONID=ABC123 を渡す。'
            'サーバの中には、番号 ABC123 の箱（セッション）ができ、demo さんの情報が入っている。'
            '③ブラウザが GET /todo/list を、Cookie の JSESSIONID=ABC123 を付けて送る。サーバは ABC123 の箱を見て、demo さんだと分かる。'
            '④サーバは 200 で、demo さんの ToDo 一覧を返す。')
    b, v = 100, 480
    lanes(s, [(b, 'ブラウザ', 'gray', 'Cookie を覚えておく', 170), (v, 'サーバ', 'teal', 'セッションを持つ', 170)], 14, 362)
    message(s, b, v, 104, '① POST /login', ['ユーザー名とパスワード'])
    message(s, v, b, 172, '② 302（ログイン成功）', ['Set-Cookie: JSESSIONID=ABC123'], back=True)
    message(s, b, v, 250, '③ GET /todo/list', ['Cookie: JSESSIONID=ABC123'])
    message(s, v, b, 330, '④ 200（demo さんのToDo一覧）', back=True)
    s.box(530, 130, 170, 56, 'ABC123 の箱', cls='purple', sub='demo さん')
    s.line(v + 6, 158, 524, 158, cls='ln ln-purple', arrow=True)
    s.text(v + 16, 110, '箱（セッション）を作る', cls='ts')
    s.text(v + 16, 250, 'ABC123 の箱を見る', cls='ts')
    s.text(v + 16, 270, '→「demo さん」', cls='ts tb purple')
    s.path('M615 238 L615 192', cls='ln ln-purple', arrow=True)
    return s


def spring_mvc():
    """Day11：Spring MVC の流れ"""
    s = Svg(720, 400, 'Spring MVC の流れ',
            'ブラウザが GET /todo/list を送ると、DispatcherServlet（Spring MVC の受付。Servlet の1つ）が受け取る。'
            '①URL に合う Controller のメソッドを探し、@GetMapping("list") が付いた TodoController.list() を呼ぶ。'
            '②Controller は Service を呼んでデータを取り、Model に入れる。③表示する View の名前 "todo/list" を返す。'
            'todo/list.jsp が、Model のデータを HTML にする。ブラウザに 200 で HTML が返る。')
    x, w = 260, 250
    s.box(20, 30, 120, 340, 'ブラウザ', cls='gray')
    s.box(x, 30, w, 56, 'DispatcherServlet', cls='purple', mono=True)
    s.text(x + w + 14, 48, 'Spring MVC の受付', cls='ts')
    s.text(x + w + 14, 68, '（Servlet の1つ）', cls='ts')
    s.box(x, 150, w, 56, 'TodoController.list()', cls='teal', mono=True)
    s.text(x + w + 14, 178, '@GetMapping("list")', cls='ts mono')
    s.box(x, 314, w, 56, 'todo/list.jsp', cls='teal', mono=True)
    s.text(x + w + 14, 332, 'Model のデータを', cls='ts')
    s.text(x + w + 14, 352, 'HTML にする', cls='ts')
    s.line(146, 58, x - 6, 58, cls='ln', arrow=True, sw=1.8)
    s.text(200, 42, 'GET /todo/list', cls='ts tb', anchor='middle')
    s.line(x + 40, 90, x + 40, 144, cls='ln', arrow=True, sw=1.8)
    s.text(x + 56, 117, '① URL に合う Controller のメソッドを探す', cls='ts')
    s.line(x + 40, 210, x + 40, 308, cls='ln', arrow=True, sw=1.8)
    s.text(x + 56, 243, '② Service を呼んでデータを取り、Model に入れる', cls='ts')
    s.text(x + 56, 273, '③ 表示する View の名前（"todo/list"）を返す', cls='ts')
    s.line(x - 6, 342, 146, 342, cls='ln ln-teal', arrow=True, sw=1.8)
    s.text(200, 326, '200（HTML）', cls='ts tb teal', anchor='middle')
    return s


def task_classes():
    """Day11 演習2：クラスの関係"""
    s = Svg(720, 220, '演習2のクラスの関係',
            'Main は、DIコンテナから TaskService を取り出す。TaskService は、コンストラクタで TaskRepository（インタフェース）を受け取る。'
            'InMemoryTaskRepository は、TaskRepository を実装したクラス。')
    s.box(20, 40, 80, 56, 'Main', cls='gray', mono=True)
    s.box(216, 40, 130, 56, 'TaskService', cls='teal', mono=True)
    s.box(474, 40, 232, 56, 'TaskRepository', cls='purple', mono=True, sub='インタフェース')
    s.box(474, 150, 232, 50, 'InMemoryTaskRepository', cls='teal', mono=True)
    s.line(106, 68, 210, 68, cls='ln', arrow=True, sw=1.8)
    s.text(158, 48, 'DIコンテナから', cls='ts', anchor='middle')
    s.text(158, 88, '取り出す', cls='ts', anchor='middle')
    s.line(352, 68, 468, 68, cls='ln', arrow=True, sw=1.8)
    s.text(410, 48, 'コンストラクタで', cls='ts', anchor='middle')
    s.text(410, 88, '受け取る', cls='ts', anchor='middle')
    s.line(590, 146, 590, 102, cls='ln', arrow=True, dashed=True, sw=1.8)
    s.text(603, 125, '実装', cls='ts')
    return s


def aop_proxy():
    """Day11 2.2 と演習3：プロキシを通した summary() の呼び出し"""
    s = Svg(720, 540, 'プロキシを通した summary() の呼び出し',
            '演習3のクラスで、Main が taskService.summary() を呼んだときの流れ。'
            '①Main の summary() の呼び出しを、Spring が作ったプロキシ（代理のクラス TaskService$$SpringCGLIB$$0）が受け取る。'
            '②プロキシが、Spring の処理を通して、ExecutionTimeLoggingAspect の @Around のメソッド logExecutionTime を呼ぶ。'
            '③logExecutionTime が計測を始める。④joinPoint.proceed() で、本物の TaskService.summary() が動く。'
            '⑤summary() が「未完了のタスクは 3 件です」を返す。⑥finally で [AOP] の行（かかった時間）を表示する。'
            '⑦logExecutionTime がメッセージをプロキシに返し、⑧プロキシが Main に返す。⑨Main がメッセージを表示する。')
    m, p, a, t = 60, 225, 450, 640
    lanes(s, [(m, 'Main', 'gray', None, 100),
              (p, 'プロキシ', 'purple', 'Spring が作る代理のクラス', 210),
              (a, 'アスペクト', 'teal', 'ExecutionTimeLoggingAspect', 220),
              (t, 'TaskService', 'teal', '本物のオブジェクト', 140)], 14, 524)
    message(s, m, p, 104, '① summary()')
    message(s, p, a, 160, '② logExecutionTime(…)', ['Spring の処理を通して呼ぶ'])
    s.text(a - 10, 212, '③ 計測を始める', cls='ts tb', anchor='end')
    s.text(a - 10, 231, '（System.nanoTime()）', cls='ts', anchor='end')
    message(s, a, t, 270, '④ proceed()', ['本物の summary()'])
    message(s, t, a, 330, '⑤ メッセージを返す', back=True)
    s.text(a - 10, 372, '⑥ finally で', cls='ts tb', anchor='end')
    s.text(a - 10, 391, '[AOP] の行を表示', cls='ts', anchor='end')
    message(s, a, p, 436, '⑦ メッセージを返す', back=True)
    message(s, p, m, 484, '⑧ 返す', back=True)
    s.text(m + 12, 510, '⑨ 表示する', cls='ts tb')
    return s


def layers():
    """Day12：アプリの層"""
    s = Svg(720, 470, 'アプリの層',
            'ブラウザから HTTP でアプリケーション層（app）へ、ドメイン層（domain）、インフラストラクチャ層と進み、SQL で PostgreSQL につながる。'
            'アプリケーション層は画面との受け渡しで、Controller、Form、JSP。例は TodoController、todo/list.jsp。'
            'ドメイン層は業務のデータとルールで、Model（データ）、Service（業務処理）、Repository（データの出し入れの約束）。例は Todo、TodoService、TodoRepository（インタフェース）。'
            'インフラストラクチャ層はデータベースとのやり取りで、MyBatis（Repository の SQL）。例は TodoRepository.xml。')
    x, w = 20, 400
    cx = x + w / 2
    s.box(cx - 80, 14, 160, 40, 'ブラウザ', cls='gray')
    s.line(cx, 58, cx, 88, cls='ln', arrow=True, sw=1.8)
    s.text(cx + 14, 73, 'HTTP', cls='ts')
    blocks = [
        (94, 78, 'purple', 'アプリケーション層（app）', ['Controller、Form、JSP'],
         ['画面との受け渡し', '例：TodoController、todo/list.jsp']),
        (180, 124, 'teal', 'ドメイン層（domain）', ['Model（データ）', 'Service（業務処理）', 'Repository（データの出し入れの約束）'],
         ['業務のデータとルール', '例：Todo、TodoService', '　　TodoRepository（インタフェース）']),
        (312, 78, 'amber', 'インフラストラクチャ層', ['MyBatis（RepositoryのSQL）'],
         ['データベースとのやり取り', '例：TodoRepository.xml']),
    ]
    for y, h, cls, name, parts, notes in blocks:
        s.rect(x, y, w, h, cls=cls, rx=8, sw=1.5)
        s.text(x + 18, y + 24, name, cls=f't tb {cls}')
        for i, p in enumerate(parts):
            s.text(x + 34, y + 52 + i * 24, p, cls=f't {cls}')
        s.text(x + w + 20, y + 24, notes[0], cls='t tb')
        for i, n in enumerate(notes[1:]):
            s.text(x + w + 20, y + 52 + i * 24, n, cls='ts')
    s.line(cx, 394, cx, 422, cls='ln', arrow=True, sw=1.8)
    s.text(cx + 14, 408, 'SQL', cls='ts')
    s.box(cx - 80, 426, 160, 36, 'PostgreSQL', cls='gray')
    return s


def prg():
    """Day15：PRG パターン。作成のあとに再読み込みすると、何が送られるかを、リダイレクトしない場合と比べる"""
    s = Svg(720, 572, 'リダイレクトしない場合と、PRG の場合の比較',
            '左は、リダイレクトしない場合。'
            '①ブラウザが POST /todo/create（「1件作って」）を送り、ToDo が1件できる。'
            '②サーバは 200 で一覧画面を返す。'
            '一覧画面を開くために最後に送ったのは POST なので、再読み込み（F5）をすると、③同じ POST /todo/create がもう一度送られ、ToDo が2件になる。'
            '④200 で一覧画面が返る。'
            '右は、PRG の場合。'
            '①ブラウザが POST /todo/create を送り、ToDo が1件できる。'
            '②サーバは 302（/todo/list へ）を返す。'
            '③ブラウザが GET /todo/list（「一覧を見せて」）を送る。'
            '④サーバは 200 で一覧画面を返す。'
            '一覧画面を開くために最後に送ったのは GET なので、再読み込みをすると、⑤GET /todo/list がもう一度送られ、ToDo は1件のまま。'
            '⑥200 で一覧画面が返る。')
    s.line(360, 16, 360, 556, cls='grid', sw=1.5)

    def panel(left, title, cls):
        """左右それぞれの見出しと、ブラウザ・サーバの線。2つの線の x を返す"""
        b, v = left + 58, left + 278
        s.text(left + 168, 24, title, cls=f't tb {cls}', anchor='middle')
        lanes(s, [(b, 'ブラウザ', 'gray', None, 104), (v, 'サーバ', 'teal', None, 104)], 44, 520)
        return b, v

    def reload(left, sub):
        s.box(left, 352, 336, 48, '再読み込み（F5）', cls='amber', sub=sub)

    def count(v, y, label, cls='teal', dashed=False):
        """そのときに保存されている ToDo の件数"""
        s.box(v - 52, y, 104, 28, label, cls=cls, dashed=dashed)

    b, v = panel(12, 'リダイレクトしない場合', 'coral')
    message(s, b, v, 130, '① POST /todo/create', ['「1件作って」'])
    count(v, 144, 'ToDo 1件')
    message(s, v, b, 328, '② 200（一覧画面）', back=True)
    reload(12, '画面を開いた POST を、もう一度送る')
    s.line(b + 6, 440, v - 6, 440, cls='ln ln-coral', arrow=True, dashed=True, sw=1.8)
    s.text(b + 20, 427, '③ POST /todo/create', cls='ts tb coral')
    s.text(b + 20, 454, '「1件作って」', cls='ts coral')
    count(v, 454, 'ToDo 2件', cls='coral', dashed=True)
    message(s, v, b, 512, '④ 200（一覧画面）', back=True)
    s.text(180, 546, '頼んでいない2件目ができる', cls='t tb coral', anchor='middle')

    b, v = panel(372, 'PRG の場合', 'teal')
    message(s, b, v, 130, '① POST /todo/create', ['「1件作って」'])
    count(v, 144, 'ToDo 1件')
    message(s, v, b, 206, '② 302（/todo/list へ）', back=True)
    message(s, b, v, 262, '③ GET /todo/list', ['「一覧を見せて」'])
    message(s, v, b, 328, '④ 200（一覧画面）', back=True)
    reload(372, '画面を開いた GET を、もう一度送る')
    message(s, b, v, 440, '⑤ GET /todo/list', ['「一覧を見せて」'])
    count(v, 454, '1件のまま')
    message(s, v, b, 512, '⑥ 200（一覧画面）', back=True)
    s.text(540, 546, 'もう一度見るだけ', cls='t tb teal', anchor='middle')
    return s


def todo_create():
    """Day15：1周目の Todo アプリの全体像（作成）"""
    s = Svg(720, 560, '1周目の Todo アプリの全体像',
            'ブラウザが POST /todo/create を送ると、TodoController.create が動く。'
            '①TodoForm にバインドし、@Validated で入力チェックをする。②TodoMapper で Todo に詰め替える。'
            '次に TodoServiceImpl.create が動く。@Transactional（AOP）が付いている。③B01 のチェックと、ID・作成日時の設定をする。'
            '次に TodoRepository.create が動く。MyBatis が作った実装。④TodoRepository.xml の INSERT を実行し、PostgreSQL に保存する。'
            '⑤成功メッセージをフラッシュ属性に入れて、302 で /todo/list へリダイレクトする。')
    x, w = 260, 260
    s.box(20, 30, 120, 196, 'ブラウザ', cls='gray')
    boxes = [(30, 'TodoController.create', 'teal', 92, []),
             (256, 'TodoServiceImpl.create', 'teal', 52, ['@Transactional（AOP）']),
             (376, 'TodoRepository.create', 'purple', 52, ['MyBatis が作った実装']),
             (496, 'PostgreSQL', 'gray', 48, [])]
    for y, name, cls, h, notes in boxes:
        s.box(x, y, w, h, name, cls=cls, mono=True)
        for n in notes:
            s.text(x + w + 14, y + h / 2, n, cls='ts')
    s.line(146, 58, x - 6, 58, cls='ln', arrow=True, sw=1.8)
    s.text(200, 42, 'POST', cls='ts tb', anchor='middle')
    s.text(200, 74, '/todo/create', cls='ts tb', anchor='middle')
    s.line(x + 40, 126, x + 40, 250, cls='ln', arrow=True, sw=1.8)
    s.text(x + 56, 172, '① TodoForm にバインド、入力チェック（@Validated）', cls='ts')
    s.text(x + 56, 204, '② TodoMapper で Todo に詰め替え', cls='ts')
    s.line(x + 40, 312, x + 40, 370, cls='ln', arrow=True, sw=1.8)
    s.text(x + 56, 341, '③ B01 のチェック、ID・作成日時の設定', cls='ts')
    s.line(x + 40, 432, x + 40, 490, cls='ln', arrow=True, sw=1.8)
    s.text(x + 56, 461, '④ TodoRepository.xml の INSERT を実行', cls='ts')
    s.line(x - 6, 106, 146, 106, cls='ln ln-teal', arrow=True, sw=1.8)
    s.text(200, 122, '⑤ 302', cls='ts tb teal', anchor='middle')
    s.text(200, 140, '/todo/list へ', cls='ts tb teal', anchor='middle')
    s.text(20, 256, '⑤ 成功メッセージを', cls='ts teal')
    s.text(20, 276, 'フラッシュ属性に入れて', cls='ts teal')
    s.text(20, 296, 'リダイレクト', cls='ts teal')
    return s


def login():
    """Day16：ログインの流れ"""
    s = Svg(720, 1170, 'ログインの流れ',
            '①ログインしていない人が GET /todo/list を送ると、Spring Security が「ログインが必要」と判断し、開こうとした URL を覚えて、302 で /login/loginForm へ移す。'
            '②GET /login/loginForm を LoginController が受け、login/loginForm.jsp（ログイン画面）を返す。'
            '③POST /login で username=demo、password=demo、_csrf を送ると、Spring Security がログイン処理を行う。自分で Controller は作らない。'
            '(a) AccountUserDetailsService.loadUserByUsername("demo") を呼び、AccountSharedService、AccountRepository を通して account テーブルから探す。'
            '(b) 入力されたパスワードと、データベースのハッシュ値を PasswordEncoder で照合する。'
            '(c) 合っていれば、ログインした人の情報（AccountUserDetails）をセッションに保存し、セッションIDを新しくする。'
            '成功なら 302 で、①で開こうとした /todo/list へ移る。失敗なら 302 で /login/loginForm?error=true へ移る。'
            '④GET /todo/list を Cookie の JSESSIONID を付けて送ると、ログイン済みなので Spring Security が通し、Spring MVC の DispatcherServlet が TodoController.list() を呼ぶ。todo/list.jsp が動いて、一覧画面が表示される。')
    b, f, m = 70, 370, 620
    lanes(s, [(b, 'ブラウザ', 'gray', None, 110), (f, 'Spring Security', 'purple', '自動で行う', 170), (m, '自分で作る部品', 'teal', None, 170)], 14, 1158)

    def step(y, lines, cls='purple', cx=f, w=290):
        h = 14 + len(lines) * 20
        s.rect(cx - w / 2, y, w, h, cls=cls, rx=6)
        for i, t in enumerate(lines):
            s.text(cx - w / 2 + 12, y + 17 + i * 20, t, cls=f'ts {cls}')

    message(s, b, f, 104, '① GET /todo/list', ['ログインしていない'])
    step(128, ['「ログインが必要」', '開こうとしたURLを覚えておく'], w=220)
    message(s, f, b, 212, '302 で /login/loginForm へ', back=True)

    message(s, b, m, 270, '② GET /login/loginForm')
    step(282, ['LoginController', '→ login/loginForm.jsp'], cls='teal', cx=m, w=180)
    message(s, m, b, 364, 'ログイン画面', back=True)

    message(s, b, f, 424, '③ POST /login', ['username=demo、password=demo、', '_csrf=…'])
    step(474, ['ログイン処理を行う（自分で Controller は作らない）'], w=340)
    message(s, f, m, 540, '(a) ユーザー名から探す')
    step(552, ['AccountUserDetailsService', '.loadUserByUsername("demo")', '→ AccountSharedService', '→ AccountRepository', '→ account テーブル'], cls='teal', cx=594, w=232)
    message(s, m, f, 696, '見つかったアカウント', back=True)
    step(712, ['(b) 入力されたパスワードと、データベースの', '　　ハッシュ値を PasswordEncoder で照合する', '(c) 合っていれば、AccountUserDetails（ログイン', '　　した人の情報）をセッションに保存し、', '　　セッションIDを新しくする'], w=330)
    message(s, f, b, 866, '成功：302 で ①の /todo/list へ', ['失敗：302 で', '/login/loginForm?error=true へ'], back=True)

    message(s, b, f, 950, '④ GET /todo/list', ['Cookie: JSESSIONID=…'])
    step(978, ['ログイン済みなので、通す'], w=190)
    message(s, f, m, 1044, 'Spring MVC を通して呼ぶ', ['DispatcherServlet'])
    step(1056, ['TodoController.list()', '→ todo/list.jsp'], cls='teal', cx=m, w=180)
    message(s, m, b, 1138, '一覧画面が表示される', back=True)
    return s


def update_comparison(protected):
    """Day18：同じ ToDo を2つのタブで編集する。"""
    title = '古い画面からの保存を止める' if protected else '古いタイトルで上書きされる'
    outcome = 'タブ2は更新できず、タブ1のタイトルが残る。' if protected else 'タブ2から送られた古いタイトルで上書きされる。'
    s = Svg(720, 336, title,
            '2つのタブで「牛乳を買う」を開く。タブ1が「牛乳を2本買う」と保存し、'
            'タブ2が古いタイトルと新しい説明「スーパーで」を送る。' + outcome)
    tab, db = 110, 595
    lanes(s, [(tab, 'タブ1・タブ2', 'gray', '同じ ToDo の編集画面', 190),
              (db, 'データベース', 'gray', '最初のタイトル：牛乳を買う', 220)], 14, 318)
    message(s, tab, db, 100, '① 2つのタブで編集画面を開く',
            ['両方の画面に「牛乳を買う」と表示' + (' ／ version = 1' if protected else '')])
    message(s, tab, db, 165, '② タブ1で「牛乳を2本買う」と保存',
            ['DB のタイトルが変更される' + (' ／ version = 2' if protected else '')])
    message(s, tab, db, 230, '③ タブ2で説明に「スーパーで」と書いて保存',
            ['古いタイトル「牛乳を買う」も送る' + (' ／ version = 1' if protected else '')])
    if protected:
        message(s, db, tab, 298, '④ 更新は0件。タイトル「牛乳を2本買う」が残る', back=True)
    else:
        # 変更が失われるところなので、注意点の色（coral）にする
        s.line(db - 6, 298, tab + 6, 298, cls='ln ln-coral', arrow=True, dashed=True, sw=1.8)
        s.text(tab + 20, 285, '④ 保存され、タイトルが「牛乳を買う」に戻る', cls='ts tb coral')
    return s


def count_limit(locked):
    """Day14・18：未完了4件のときに、2つの処理が同時に作成する"""
    a, d, b = 100, 360, 620
    if locked:
        s = Svg(720, 366, '数える前に同じ行をロックする',
                '未完了が4件ある。Aが account の demo の行をロックし、4件と数える。Bも同じ行をロックしようとして待つ。'
                'Aが登録して確定し、5件になる。ロックが外れてBが進み、5件と数えるので、作成しない。')
    else:
        s = Svg(720, 366, '2人とも4件と数えて、6件になる',
                '未完了が4件ある。Aが数えて4件、Bも数えて4件。Aが登録して確定し、5件になる。'
                'Bは4件と数えたまま登録して確定し、6件になる。')
    bottom = 320
    lanes(s, [(a, 'A', 'teal', 'タブ1の作成', 150), (d, 'データベース', 'gray', '最初の未完了：4件', 190),
              (b, 'B', 'teal', 'タブ2の作成', 150)], 14, bottom)

    def step(x, y, label, below, cls='', dashed=False):
        """x（A か B）からデータベースへの矢印。文字は、その間に書く"""
        s.line(x + (6 if x < d else -6), y, d - (6 if x < d else -6), y,
               cls='ln' + (f' ln-{cls}' if cls else ''), arrow=True, dashed=dashed, sw=1.8)
        left = (a if x < d else d) + 16
        s.text(left, y - 13, label, cls='ts tb' + (f' {cls}' if cls else ''))
        s.text(left, y + 14, below, cls='ts' + (f' {cls}' if cls else ''))

    if locked:
        step(a, 104, '① demo の行をロックして数える', '4件 → 作成してよい')
        step(b, 164, '② 同じ行をロックしようとする', '結果が返らない（待つ）', cls='amber', dashed=True)
        step(a, 224, '③ 登録して確定する', '未完了は5件。ロックが外れる')
        step(b, 284, '④ ロックできたので数える', '5件 → 作成しない')
        s.text(d, 344, '最後の未完了：5件', cls='t tb teal', anchor='middle')
    else:
        step(a, 104, '① 未完了を数える', '4件 → 作成してよい')
        step(b, 164, '② 未完了を数える', '4件 → 作成してよい')
        step(a, 224, '③ 登録して確定する', '未完了は5件になる')
        step(b, 284, '④ 4件のつもりで登録して確定', '未完了は6件になる', cls='coral', dashed=True)
        s.text(d, 344, '最後の未完了：6件', cls='t tb coral', anchor='middle')
    return s


FIGURES = {
    'client-server': client_server,
    'session': session,
    'spring-mvc': spring_mvc,
    'task-classes': task_classes,
    'aop-proxy': aop_proxy,
    'layers': layers,
    'prg': prg,
    'todo-create': todo_create,
    'login': login,
    'update-overwrite': lambda: update_comparison(protected=False),
    'count-race': lambda: count_limit(locked=False),
    'count-lock': lambda: count_limit(locked=True),
    'update-version': lambda: update_comparison(protected=True),
}
