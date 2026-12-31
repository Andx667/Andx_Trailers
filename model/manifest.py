"""export/manifest.json, shared by several exports and bakes that run side by side, and the groups of models they split into."""
import contextlib, json, os, re, time
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'export', 'manifest.json')
GROUPS = {'t15': (('T15', 'T15Bed'), r'^T15_'), 'kpa': (('KPA', 'KPAIn'), r'^KPA_'), 'gen': (('GEN', 'GENIn'), r'^GEN_'), 'wtr': (('WTR', 'WTRIn'), r'^WTR_'), 'tfk': (('TFK', 'TFKRoof', 'TFKTop'), r'^TFK_')}      # a group for every trailer: its sheets, names of its models


def group_of(name): return next((g for g, (_, x) in GROUPS.items() if re.search(x, name)), 'rest')
def sheets_of(group, sheets): return [s for s in sheets if next((g for g, (q, _) in GROUPS.items() if s in q), 'rest') == group]
def no_user_name(fbx):
    """takes the name of the user out of the paths in an exported file. A running Workbench reads fresh files at once and locks them for a moment"""
    user = os.path.basename(os.path.expanduser('~')).encode()
    for i in range(50):
        try:
            data = open(fbx, 'rb').read()
            for s in (b'\\', b'/'): data = data.replace(b'Users' + s + user, b'Users' + s + b'x' * len(user))
            open(fbx, 'wb').write(data); return
        except PermissionError:
            if i == 49: raise
            time.sleep(.2)


def asked(argv): return next((g for g in (*GROUPS, 'rest') if g in argv), '')
def read(): return json.load(open(FILE)) if os.path.exists(FILE) else {}


@contextlib.contextmanager
def lock():
    for _ in range(600):
        try: os.close(os.open(FILE + '.lock', os.O_CREAT | os.O_EXCL)); break
        except FileExistsError: time.sleep(.1)
    else: raise SystemExit('manifest.json.lock is left over from a crash, delete it')
    try: yield
    finally: os.remove(FILE + '.lock')


def merge(part, deep=()):
    """adds part to the file; the keys in deep are dictionaries that are joined"""
    with lock():
        m = read(); m.update({k: {**m.get(k, {}), **v} if k in deep else v for k, v in part.items()}); json.dump(m, open(FILE, 'w'), indent=1)
