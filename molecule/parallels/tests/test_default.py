"""Role testing files using testinfra."""


def test_vm_has_started(host):
    command = r"""virsh list | egrep -c 'fedoraGuestVM\s*running'"""
    with host.sudo():
        cmd = host.run(command)
        assert '1' in cmd.stdout


def test_vm_ip_has_been_defined(host):
    command = r"""virsh net-dumpxml default | \
    xmllint --xpath '/network/ip/dhcp/host' - | grep -c 'ip='"""
    with host.sudo():
        cmd = host.run(command)
        assert '1' in cmd.stdout


def test_vm_resource_sharing_xml_and_host_tuning(host):
    with host.sudo():
        xml_cmd = host.run("virsh dumpxml fedoraGuestVM")
        assert xml_cmd.rc == 0
        xml = xml_cmd.stdout
        assert "mode='ondemand'" in xml or 'mode="ondemand"' in xml
        assert "<shares>512</shares>" in xml
        assert "autodeflate='on'" in xml or 'autodeflate="on"' in xml
        assert (
            "freePageReporting='on'" in xml
            or 'freePageReporting="on"' in xml
        )
        assert "discard='unmap'" in xml or 'discard="unmap"' in xml
        assert "detect_zeroes='unmap'" in xml or 'detect_zeroes="unmap"' in xml
        assert "dev='vda'" in xml or 'dev="vda"' in xml
        assert "iothread='1'" in xml or 'iothread="1"' in xml

        slice_live = host.run(
            "systemctl show machine.slice -p CPUWeight -p IOWeight"
        )
        assert "CPUWeight=50" in slice_live.stdout
        assert "IOWeight=50" in slice_live.stdout

        sched = host.run("virsh schedinfo fedoraGuestVM")
        assert sched.rc == 0
        assert "512" in sched.stdout

        memstat = host.run("virsh dommemstat fedoraGuestVM")
        assert memstat.rc == 0
        assert "actual" in memstat.stdout
        assert "rss" in memstat.stdout
