"""Patches for the pinned PortMaster GUI and its bundled Python modules."""


def patch(name, data):
    text = data.decode()

    def swap(old, new, count=1):
        nonlocal text
        if text.count(old) != count:
            raise ValueError((name, old, text.count(old)))
        text = text.replace(old, new)

    if name == 'harbour.py':
        swap('    def port_info_attrs(self, port_info):', '''    def arm32(self, info):
        name = str(info.get('name', '')).casefold()
        if name in ('2048.zip', 'clockwind.zip', 'dinolove2d.zip'):
            return True
        arch = info.get('attr', {}).get('arch')
        if not arch:
            for source in self.sources.values():
                arch = getattr(source, '_info', {}).get(name, {}).get('attr', {}).get('arch')
                if arch:
                    break
        if isinstance(arch, str):
            arch = [arch]
        return any(str(a).lower() in ('armhf', 'arm32', 'armv7', 'armv7l') for a in (arch or []))

    def port_info_attrs(self, port_info):''')
        swap("        attrs = []\n        runtime = port_info", """        attrs = ['arm32'] if self.arm32(port_info) else []
        runtime = port_info""")
    elif name == 'pugscene.py':
        swap('            "rtr":              ', '            "arm32":            "ARM32",\n            "rtr":              ')
        swap("['rtr', 'mono', 'godot',", "['arm32', 'rtr', 'mono', 'godot',")
        swap("self.all_ports[port_name]['attr']['title']\n", "self.tag_title(port_name)\n", 2)
        swap("class PortListBaseScene():", """class PortListBaseScene():
    def tag_title(self, name):
        info = self.all_ports[name]
        title = info['attr']['title']
        return pySDL2gui.ArmTitle(title) if self.gui.hm.arm32(info) else title
""")
        swap('            if "music" in region_data:', '''            if section in ("ports_list", "featured_ports") and "{port_info.image}" in region_data.get("image", ""):
                continue
            if "music" in region_data:''')
        swap('        self.gui.set_port_info(self.port_name, self.port_info)', '''        self.gui.set_port_info(self.port_name, self.port_info)
        self.gui.set_data("port_info.image", str(self.gui.get_port_image(self.port_name)))''')
    elif name == 'pySDL2gui.py':
        swap('class GUI:', '''class ArmTitle(str):
    """List title with an ARM32 badge. Keep search and sorting unchanged."""


class GUI:''')
        swap('            for zz, t in enumerate(self.list[start: start + self.page_size], i):',
             '''            for zz, t in enumerate(self.list[start: start + self.page_size], i):
                irect = text_area.copy()
                irect.y += (zz - start) * (itemsize + self.item_spacer)
                irect.height = itemsize''')
        swap('                if isinstance(t, (list, tuple)):\n                    bar = self._verify_bar(None, t, irect,', '''                if isinstance(t, ArmTitle) and irect.width >= 100:
                    pill = Rect(irect.x + 2, irect.y + (itemsize - 16) // 2, 49, 16)
                    self.renderer.fill(pill.sdl(), (52, 222, 139, 255))
                    label = self.texts.render_text('ARM32', self.font, 12)
                    with label.with_color_mod((9, 40, 33)):
                        label.draw_in(pill, fit=True)
                    irect.x += 55
                    irect.width -= 55
                if isinstance(t, (list, tuple)):
                    bar = self._verify_bar(None, t, irect,''')
    elif name == 'pugwash':
        swap('        # Only decode the preview when the selection has settled.\n        self._preview = (time.monotonic() + 0.14, port_name)', '')
        swap('            self._preview = None\n            self.set_data("port_info.name"', '            self.set_data("port_info.name"')
        start = text.index('        preview = getattr(self, "_preview"')
        end = text.index('        ## Check for any keys', start)
        text = text[:start] + text[end:]
        swap('        kept = 0\n        for key in manager.cache[:]:', '''        visible = self.text_data.get("port_info.image")
        for key in manager.cache[:]:''')
        swap('            kept += 1\n            if kept > 4:', '            if str(key) != visible:')
        swap('        if name is None:\n            # If name is none', '''        previous = self.scenes[-1][1][-1]
        if name is None:
            # If name is none''')
        swap('        if not self.scenes[-1][1][-1].active:', '''        if isinstance(previous, PortInfoScene) and previous not in self.all_scenes():
            for region, template in previous.image_regions.values():
                if "{port_info.image}" in template:
                    region.image = None
            self.set_data("port_info.image", "NO_IMAGE")
            self.trim_previews()
        if not self.scenes[-1][1][-1].active:''')
    else:
        raise ValueError(name)
    compile(text, name, 'exec')
    return text.encode()
