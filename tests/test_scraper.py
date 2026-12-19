import asyncio
import unittest
from unittest.mock import patch

import scraper


class ProxyHealthFilterTests(unittest.TestCase):
    def test_build_mtproxy_header(self):
        header = scraper.build_mtproxy_header("fe" + "01" * 16)
        self.assertEqual(len(header), 64)

    def test_parse_proxy_params_rejects_invalid_port(self):
        self.assertIsNone(
            scraper.parse_proxy_params(
                "tg://proxy?server=example.com&port=65536&secret=fe"
                + "01" * 16
            )
        )

    def test_filter_proxy_links_classifies_health(self):
        async def active_handler(reader, writer):
            await reader.readexactly(64)
            await asyncio.sleep(1)
            writer.close()
            await writer.wait_closed()

        async def dead_handler(reader, writer):
            await reader.readexactly(64)
            writer.close()
            await writer.wait_closed()

        async def run():
            active_server = await asyncio.start_server(
                active_handler,
                "127.0.0.1",
                0,
            )
            dead_server = await asyncio.start_server(
                dead_handler,
                "127.0.0.1",
                0,
            )
            active_port = active_server.sockets[0].getsockname()[1]
            dead_port = dead_server.sockets[0].getsockname()[1]
            links = [
                f"tg://proxy?server=127.0.0.1&port={active_port}"
                "&secret=fe" + "01" * 16,
                f"tg://proxy?server=127.0.0.1&port={dead_port}"
                "&secret=fe" + "01" * 16,
            ]
            try:
                active, unstable, dead = await scraper.filter_proxy_links(
                    links,
                    timeout=1,
                    attempts=3,
                    concurrency=2,
                )
            finally:
                active_server.close()
                dead_server.close()
                await active_server.wait_closed()
                await dead_server.wait_closed()
            return active, unstable, dead, links

        active, unstable, dead, links = asyncio.run(run())
        self.assertEqual(active, [links[0]])
        self.assertEqual(unstable, [])
        self.assertEqual(len(dead), 1)

    def test_filter_proxy_links_classifies_unstable(self):
        calls = 0

        async def fake_probe(proxy, timeout):
            nonlocal calls
            calls += 1
            return 0.1 if calls == 1 else None

        async def run():
            with patch("scraper.probe_proxy", fake_probe):
                return await scraper.filter_proxy_links(
                    [
                        "tg://proxy?server=unstable.example&port=443"
                        "&secret=fe" + "01" * 16,
                    ],
                    attempts=3,
                )

        active, unstable, dead = asyncio.run(run())
        self.assertEqual(active, [])
        self.assertEqual(len(unstable), 1)
        self.assertEqual(dead, [])


if __name__ == "__main__":
    unittest.main()
