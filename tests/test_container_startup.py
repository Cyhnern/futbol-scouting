import unittest
from unittest.mock import patch
import pyodbc
import docker_entrypoint


class ContainerStartupTests(unittest.TestCase):
    def test_external_server_is_not_initialized(self):
        with patch.dict('os.environ', {'AUTO_INIT_DB':'false'}), \
             patch.object(docker_entrypoint, 'wait_for_database'), \
             patch.object(docker_entrypoint, 'setup_database') as setup, \
             patch.object(docker_entrypoint, 'update_labels') as update, \
             patch.object(docker_entrypoint, 'get_db_connection') as connect, \
             patch('sys.argv', ['docker_entrypoint.py']), \
             patch('os.execvp') as execute:
            docker_entrypoint.main()
            setup.assert_not_called()
            update.assert_not_called()
            connect.return_value.close.assert_called_once()
            self.assertEqual(execute.call_args.args[0], 'gunicorn')

    def test_database_wait_times_out(self):
        with patch.object(docker_entrypoint, 'get_db_connection', side_effect=pyodbc.Error('unavailable')), \
             patch('time.monotonic', side_effect=[0, 181]), \
             patch('time.sleep') as sleep:
            with self.assertRaisesRegex(RuntimeError, 'SQL Server not ready'):
                docker_entrypoint.wait_for_database()
            sleep.assert_not_called()
