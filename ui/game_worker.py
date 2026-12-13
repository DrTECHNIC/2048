"""Изолированное выполнение игровых операций без объектов Tkinter."""

from multiprocessing import get_context


def _run(connection):
    try:
        while True:
            try:
                model, method, args = connection.recv()
            except EOFError:
                return
            try:
                outcome = getattr(model, method)(*args)
            except Exception as exc:
                response = (False, "{}: {}".format(type(exc).__name__, exc), None)
            else:
                response = (True, model, outcome)
            connection.send(response)
    except (EOFError, OSError):
        return
    finally:
        connection.close()


class GameWorker:
    """Один дочерний процесс на окно; одновременно выполняется одна операция."""

    def __init__(self):
        context = get_context("spawn")
        self._connection, child = context.Pipe()
        self._process = context.Process(target=_run, args=(child,), daemon=True)
        self._closed = False
        self._pending = False
        try:
            self._process.start()
        except Exception:
            self._connection.close()
            self._process.close()
            raise
        finally:
            child.close()

    def request(self, model, method, args):
        """Передаёт сериализованную модель; рабочий процесс не меняет оригинал."""
        if self._closed or self._pending:
            raise RuntimeError("Рабочий процесс недоступен или занят")
        self._connection.send((model, method, args))
        self._pending = True

    def poll(self):
        """Возвращает результат завершённой операции или None, пока она выполняется."""
        if self._closed or not self._pending:
            raise RuntimeError("Нет активной операции")
        try:
            if self._connection.poll():
                response = self._connection.recv()
                self._pending = False
                return response
        except (EOFError, OSError) as exc:
            raise RuntimeError("Рабочий процесс завершился без результата") from exc
        if not self._process.is_alive():
            raise RuntimeError("Рабочий процесс завершился без результата")
        return None

    def close(self):
        """Прерывает вычисление и освобождает процесс и канал связи."""
        if self._closed:
            return
        self._connection.close()
        if self._process.is_alive():
            self._process.terminate()
        self._process.join(timeout=0.25)
        if self._process.is_alive():
            self._process.kill()
            self._process.join()
        self._process.close()
        self._pending = False
        self._closed = True
