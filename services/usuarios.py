
def buscar_usuario(usuarios, usuario_id):
    if usuario_id < 0 or usuario_id >= len(usuarios):
        return None

    return usuarios[usuario_id]


def crear_usuario(usuarios, usuario):
    usuarios.append(usuario)
    return usuario


def actualizar_usuario(usuarios, usuario_id, usuario_actualizado):
    if usuario_id < 0 or usuario_id >= len(usuarios):
        return None

    usuarios[usuario_id] = usuario_actualizado
    return usuario_actualizado


def eliminar_usuario(usuarios, usuario_id):
    if usuario_id < 0 or usuario_id >= len(usuarios):
        return None

    return usuarios.pop(usuario_id)
