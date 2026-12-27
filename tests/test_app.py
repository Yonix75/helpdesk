import app as m

def test_parcours(tmp_path):
    m.DB = str(tmp_path / "t.db")
    c = m.app.test_client()
    assert c.get("/health").status_code == 200
    assert "VPN" in c.get("/?topic=vpn").get_data(as_text=True)
    assert "Ticket n° 1" in c.post("/ticket", data={"description": "test"}).get_data(as_text=True)
    assert c.post("/ticket", data={"description": " "}).status_code == 400
    assert b"helpdesk_tickets_total" in c.get("/metrics").data
