#!/bin/bash

export PYTHONPATH="$(pwd):$PYTHONPATH"

assert() {
    if [ "$@" ]
    then
        return
    else
        echo "$@ - failed" >&2
    fi
}

tohash() {
    md5sum | cut -d ' ' -f1
}

byhash() {
    if [ "$#" -lt 2 ]
    then
        echo ======================== "$(eval "$1" | tohash)"
        echo "$(eval "$1")"
        echo ========================
        return
    fi

    if [ "$(eval "$1" | tohash)" != "$2" ]
    then
        echo "'$1' - failed" >&2
    fi
}

tcomp() {
    python -m tcomp "$@"
}

case1() {
    echo -n '<li>kk</li><p><b>ear</b></p>k<?php ll ?>'
}

case2() {
    case1
    echo other text
}

case3() {
    echo '<li>list <b>2<?php llllllll ?></b></li>'
}

case_html() {
    echo '<tcomp href="/html.tcomp"><h1>TITLE</h1></tcomp>'
}

case_multiple() {
    echo '<tcomp href="/multiple.tcomp"><li>N1</li><li>N2</li></tcomp>'
}

cd "$(dirname "$0")"

mkdir -p tests
cd tests

byhash "case1 | tcomp" 6ef7de1ac1b38ea0e3fbbd4f7d1a68d5
byhash "case1 | tcomp -d" 6ef7de1ac1b38ea0e3fbbd4f7d1a68d5
byhash "case1 | tcomp -s" 47565e9c5261bc9fca276a538fa5553f
byhash "case1 | tcomp -d -s" 6ef7de1ac1b38ea0e3fbbd4f7d1a68d5
byhash "case1 | tcomp -s -d -s" 6ef7de1ac1b38ea0e3fbbd4f7d1a68d5
byhash "case2 | tcomp -s" 002a69527c48eb4e24cf6a497944ec54
byhash "case3 | tcomp -s" 7122a92966dfbbfdaf57e5e3ec96338f

byhash "case_html | tcomp" a6e41a4b4f53fc4a170c7203133bf096
byhash "case_multiple | tcomp" 384b2a34c7171eafa522436d9f776a7b

cd ..

byhash "tcomp -P tests tests/dir/first.tcomp" 5f8987e2a2e1258a103a188d694008d1
byhash "cat tests/dir/first.tcomp | tcomp -P tests -p tests/dir" 5f8987e2a2e1258a103a188d694008d1
byhash "tcomp -P tests tests/dir/second.tcomp" 52b88814c146c7efe88bec6709a48065
byhash "tcomp -P tests tests/dir/other.tcomp" 1c7355a0f4cd9b6d1df2f93cf7344264
byhash "tcomp -P tests tests/shell-tcomp.tcomp" 9ab5acd90a49e0b8c71285a440bec6eb
byhash "tcomp -P tests tests/shell-html.tcomp" c254914665e99d7f4e837d8d3a08651d
byhash "tcomp -P tests tests/shell-php.tcomp" b068b0e25a1d692eb508e6b16ad2d0e1
byhash "tcomp -P tests tests/shell-file.tcomp" cdc31ba418c6844672b11f2bcd4c5db2
byhash "tcomp -P tests tests/shell-base32.tcomp" c7ad93d147f43ef6e49877354d000170
byhash "tcomp -P tests tests/shell-base64.tcomp" 1f0ae26af05407e7ca3470ed0f0c8ef0
byhash "tcomp -P tests tests/shell-markdown.tcomp" 401d14a4bbc072431aab115623354808
byhash "tcomp -P tests tests/shell-input.tcomp" 5e1243816bed1906fc3c8222a0a7cf76

cd tests

byhash "tcomp empty-href.tcomp" d3415c8716f8e4c6eae773ae1783fe38
