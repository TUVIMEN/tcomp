#!/usr/bin/env python
# by Dominik Stanisław Suchora <hexderm@gmail.com>
# License: GNU GPLv3

import os
from io import BytesIO

import base64
import subprocess

from reliq import reliq


def exec_shell(command: bytes) -> bytes:
    return subprocess.run([command], shell=True, stdout=subprocess.PIPE).stdout


def load_file(path: str) -> bytes:
    with open(path, "rb") as f:
        return f.read()


def path_translate(newpath: str, oldpath: str, rootpath: str) -> str:
    if newpath[:1] == "/":
        return os.path.join(rootpath, newpath[1:])

    return os.path.abspath(os.path.join(oldpath, newpath))


def exec_tcomp_tag(
    tag: reliq, dynamic: bool, path: str, rootpath: str, input: bytes | None
) -> bytes:
    attrs = tag.attrib

    if attrs.get("insides") is not None:
        if input is None:
            return b""
        return input

    if (attrs.get("static") is not None and dynamic) or (
        attrs.get("dynamic") is not None and not dynamic
    ):
        return b""

    call_input = input

    def tcomp_conv(x):
        return exec_tcomp(x, dynamic, path, rootpath, call_input)

    if attrs.get("php") is not None:
        type_conv = lambda x: exec_php(x, dynamic)
    elif attrs.get("markdown") is not None:
        type_conv = exec_markdown
    elif attrs.get("html") is not None:
        type_conv = exec_html
    elif attrs.get("file") is not None:
        type_conv = exec_file
    elif attrs.get("base32") is not None:
        type_conv = exec_base32
    elif attrs.get("base64") is not None:
        type_conv = exec_base64
    # elif attrs['tcomp'] is not None:
    else:
        type_conv = tcomp_conv

    call_src = None
    if (x := attrs.get("href")) is not None and x != "":
        file_path = path_translate(x, path, rootpath)
        call_src = load_file(file_path)
        path = os.path.dirname(file_path)
    elif (x := attrs.get("shell")) is not None and x != "":
        call_src = exec_shell(x)

    insides = tag.insides_raw
    empty = insides == b""
    call_input = type_conv(insides)

    if call_src is None:
        return call_input
    elif empty:
        return type_conv(call_src)
    else:
        return tcomp_conv(call_src)


def exec_tcomp(
    data: bytes, dynamic: bool, path: str, rootpath: str, input: bytes | None
) -> bytes:
    rq = reliq(data)
    tags = rq.everything()
    tagsl = len(tags)
    if tagsl == 0:
        return data
    data_ptr = rq.struct.struct.data

    prevpath = os.getcwd()
    os.chdir(path)

    with BytesIO() as out:
        i = 0
        prev = -1
        while i < tagsl:
            while i < tagsl and (
                tags[i].type is not reliq.Type.tag
                or (
                    tags[i].name_raw != b"tcomp"
                    and (dynamic or tags[i].name_raw != b"php")
                )
            ):
                i += 1

            if i >= tagsl:
                break

            if prev == -1:
                prev_p = 0
            else:
                all = tags[prev].single.hnode.all
                prev_p = all.b + all.s - data_ptr
            cur_p = tags[i].single.hnode.all.b - data_ptr
            out.write(data[prev_p:cur_p])

            tag = tags[i]

            if tags[i].name_raw == b"tcomp":
                out.write(exec_tcomp_tag(tag, dynamic, path, rootpath, input))

            prev = i
            i += tag.tag_count + 1

        all = tags[prev].single.hnode.all
        if prev == -1:
            prev_p = 0
        else:
            prev_p = all.b + all.s - data_ptr
        out.write(data[prev_p:])

        os.chdir(prevpath)
        return out.getvalue()


def exec_markdown(data: bytes) -> bytes:
    return subprocess.run(
        [
            "/usr/bin/pandoc",
            "-f",
            "gfm",
            "-t",
            "html",
            "--highlight-style=pygments",
        ],
        input=data,
        stdout=subprocess.PIPE,
    ).stdout


def exec_php(data: bytes, dynamic: bool) -> bytes:
    if not dynamic:
        return b""
    return b"<?php\n" + data + b"\n?>"


def exec_html(data: bytes) -> bytes:
    return data


def exec_file(data: bytes) -> bytes:
    return reliq.encode(data, True)


def exec_base64(data: bytes) -> bytes:
    return base64.b64encode(data)


def exec_base32(data: bytes) -> bytes:
    return base64.b32encode(data)


def exec(data: bytes, dynamic: bool, path: str, rootpath: str | None = None) -> bytes:
    path = os.path.abspath(path)
    if rootpath is None:
        rootpath = os.path.dirname(path)
    else:
        rootpath = os.path.abspath(rootpath)

    os.environ["ROOT_PATH"] = rootpath

    return exec_tcomp(data, dynamic, path, rootpath, None)
