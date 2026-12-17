from core.auth import register
from core.db import run_sql
from core.training import save_answer, save_test_result


def count_rows(user_id):
    progress = run_sql("SELECT COUNT(*) FROM progress WHERE user_id = %s", (user_id,), "one")[0]
    tests = run_sql("SELECT COUNT(*) FROM test_results WHERE user_id = %s", (user_id,), "one")[0]
    return progress, tests


run_sql("DELETE FROM users WHERE login = %s", ("cascade_test",))
register("cascade_test", "test123", "Проверка")
user_id = run_sql("SELECT id FROM users WHERE login = %s", ("cascade_test",), "one")[0]

for word_id in (1, 2, 3):
    save_answer(user_id, word_id, True)
save_test_result(user_id, [{"right": True}, {"right": False}])

print("До удаления: progress — {}, test_results — {}".format(*count_rows(user_id)))
run_sql("DELETE FROM users WHERE id = %s", (user_id,))
print("После удаления: progress — {}, test_results — {}".format(*count_rows(user_id)))
