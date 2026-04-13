# Octet for MicroPython
# This is unreleased software, not for distribution
# (c) Copyright 2026 Fathom Information Design

# namespace and runner code adapted from:
# https://github.com/justvanrossum/drawbot-skia

import os

from sketch import Sketch

# filename = 'pico_final_draft.py'
filename = 'screen_test.py'

def makeNamespace(*objects, **kwargs):
    namespace = kwargs
    for obj in objects:
        for name in dir(obj):
            if not name.startswith("_"):
                # print(name)
                namespace[name] = getattr(obj, name)
    return namespace


def makeOctetNamespace(sketch):
    from sketch import Image
    import math
    # import random

    # first put the image feller in there
    additionalNames = dict(Image=Image)

    # additionalNames['wheels'] = sketch

    # interesting idea, though gonna use the other versions for now
    # for name in ["random", "randint", "choice", "shuffle"]:
    #     additionalNames[name] = getattr(random, name)

    # these are all *args, passing to the main makeNamespace() function
    return makeNamespace(math, sketch, **additionalNames)


# def runScript(sourcePath, namespace=None):
#     with open(sourcePath, encoding="utf-8") as f:
#         source = f.read()
#     runScriptSource(source, sourcePath, namespace)


def runScriptSource(source, sourcePath, globalSpace, localSpace):
    import os

    if globalSpace is None:
        globalSpace = { }

    # os.path.exists() not available MicroPython,
    # and we're not really using this for now anyway
    # if os.path.exists(sourcePath):
    #     sourcePath = os.path.normpath(os.path.abspath(sourcePath))

    globalSpace.update({
        "__name__": "__main__",
        "__file__": sourcePath
    })

    if False and sourcePath:
        sourcePath = os.path.normpath(os.path.abspath(sourcePath))
        parentDir = os.path.dirname(sourcePath)
        saveDir = os.getcwd()
    else:
        parentDir = None
        saveDir = None

    # after everything, need to jam all these vars into the global space
    source += '\nglobals().update(locals())'

    code = compile(source, sourcePath, "exec")

    if parentDir is not None:
        os.chdir(parentDir)
    try:
        exec(code, globalSpace, localSpace)

        # print(globals())
        # print(locals())
        globals().update(localSpace)
        # locals().update(localSpace)

        # assign local overrides for setup(), draw() and friends
        # to _wheels, the already-built Sketch object

        if 'setup' in localSpace:
            setattr(_wheels, 'setup', setup)

        if 'draw' in localSpace:
            setattr(_wheels, 'draw', draw)

        if 'buttonPress' in localSpace:
            setattr(_wheels, 'buttonPress', buttonPress)

        if 'buttonRelease' in localSpace:
            setattr(_wheels, 'buttonRelease', buttonRelease)

        _wheels.loop()

    finally:
        if saveDir is not None:
            os.chdir(saveDir)


def main():
    sketch = Sketch()
    globalSpace = makeOctetNamespace(sketch)

    # filename = 'work.py'
    try:
        with open(filename, encoding="utf-8") as f:
            source = f.read()
            localSpace = { '_wheels': sketch }
            runScriptSource(source, filename, globalSpace, localSpace)

    except OSError as e:
        import errno
        if e.errno == errno.ENOENT:
            print(f'{filename} does not exist')
        else:
            raise e


if __name__ == "__main__":
    main()
