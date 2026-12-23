# -*- coding: utf-8 -*-
"""
Elementum Torrent Player
Interface minimalista: recebe links Magnet ou arquivos/URLs .torrent.
O motor Elementum original continua responsável pela reprodução.
"""
import os
import sys
import urllib
import urllib.parse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'resources', 'site-packages'))

from kodi_six import xbmc, xbmcplugin, xbmcgui
from elementum import navigation

ADDON_ID = 'plugin.video.elementum'
BASE = 'plugin://%s' % ADDON_ID
HANDLE = int(sys.argv[1]) if len(sys.argv) > 1 else -1


def _notify(message):
    try:
        xbmcgui.Dialog().notification('Torrent Player', message, xbmcgui.NOTIFICATION_INFO, 4000)
    except Exception:
        pass


def _play_uri(uri):
    uri = (uri or '').strip()
    if not uri:
        _notify('Link vazio.')
        return
    # O endpoint /play?uri= é o resolvedor nativo do Elementum.
    target = BASE + '/play?uri=' + urllib.parse.quote_plus(uri.encode('utf-8') if sys.version_info[0] < 3 else uri)
    xbmc.executebuiltin('PlayMedia(%s)' % target)


def _root_menu():
    items = [
        ('Reproduzir link Magnet / URL .torrent', BASE + '/?action=link', True),
        ('Abrir arquivo .torrent local', BASE + '/?action=file', True),
        ('Configurações do mecanismo', BASE + '/?action=settings', False),
    ]
    for label, path, playable in items:
        li = xbmcgui.ListItem(label=label)
        li.setProperty('isPlayable', 'false')
        xbmcplugin.addDirectoryItem(HANDLE, path, li, isFolder=not playable)
    xbmcplugin.endOfDirectory(HANDLE, succeeded=True, cacheToDisc=False)


def _dispatch():
    query = {}
    if len(sys.argv) > 2:
        query = dict(urllib.parse.parse_qsl(sys.argv[2].lstrip('?')))
    action = query.get('action', '')

    if action == 'link':
        keyboard = xbmc.Keyboard('', 'Cole o link Magnet ou a URL do arquivo .torrent')
        keyboard.doModal()
        if keyboard.isConfirmed():
            _play_uri(keyboard.getText())
        xbmcplugin.endOfDirectory(HANDLE, succeeded=True, cacheToDisc=False)
        return True

    if action == 'file':
        try:
            path = xbmcgui.Dialog().browse(1, 'Selecione um arquivo .torrent', 'files', '.torrent')
        except TypeError:
            path = xbmcgui.Dialog().browse(1, 'Selecione um arquivo .torrent', 'files')
        if path:
            _play_uri(path)
        xbmcplugin.endOfDirectory(HANDLE, succeeded=True, cacheToDisc=False)
        return True

    if action == 'settings':
        xbmc.executebuiltin('Addon.OpenSettings(%s)' % ADDON_ID)
        xbmcplugin.endOfDirectory(HANDLE, succeeded=True, cacheToDisc=False)
        return True

    # Qualquer rota interna (inclusive /play?uri=...) permanece no código original.
    return False


if len(sys.argv) > 2 and ('/play' in sys.argv[0] or 'playuri' in sys.argv[0]):
    navigation.run()
elif not _dispatch():
    _root_menu()
