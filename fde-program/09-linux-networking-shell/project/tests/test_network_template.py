"""Rules that the AWS network must keep, even when somebody changes the template later."""
import ipaddress

import pytest
import yaml

from conftest import ROOT


class Loader(yaml.SafeLoader):
    pass


def tag(loader, suffix, node):
    make = {yaml.ScalarNode: loader.construct_scalar, yaml.SequenceNode: loader.construct_sequence, yaml.MappingNode: loader.construct_mapping}[type(node)]
    return {suffix: make(node, deep=True) if not isinstance(node, yaml.ScalarNode) else make(node)}


Loader.add_multi_constructor("!", tag)
RESOURCES = yaml.load((ROOT / "aws/network.yaml").read_text(), Loader)["Resources"]
of_type = lambda name: {k: r["Properties"] for k, r in RESOURCES.items() if r["Type"] == name}  # noqa: E731


def test_subnets_do_not_overlap_and_fit_into_the_network():
    vpc = ipaddress.ip_network(RESOURCES["Vpc"]["Properties"]["CidrBlock"])
    subnets = [ipaddress.ip_network(s["CidrBlock"]) for s in of_type("AWS::EC2::Subnet").values()]
    assert len(subnets) == 4 and all(s.subnet_of(vpc) for s in subnets)
    assert not any(a.overlaps(b) for a in subnets for b in subnets if a is not b)


def test_nothing_is_open_to_the_internet():
    for name, group in of_type("AWS::EC2::SecurityGroup").items():
        for rule in group["SecurityGroupIngress"]:
            assert rule.get("CidrIp") != "0.0.0.0/0", name


@pytest.mark.parametrize("server", ["Router", "PrivateServer"])
def test_servers_are_modern(server):
    settings = RESOURCES[server]["Properties"]
    assert settings["MetadataOptions"]["HttpTokens"] == "required"
    assert all(d["Ebs"]["Encrypted"] for d in settings["BlockDeviceMappings"])


def test_only_the_router_passes_packets_on_and_has_a_public_address():
    assert RESOURCES["Router"]["Properties"]["SourceDestCheck"] is False
    assert RESOURCES["Router"]["Properties"]["NetworkInterfaces"][0]["AssociatePublicIpAddress"] is True
    assert "SourceDestCheck" not in RESOURCES["PrivateServer"]["Properties"]
    assert RESOURCES["PrivateServer"]["Properties"]["SubnetId"] == {"Ref": "PrivateA"}


def test_the_private_server_can_add_backups_but_not_delete_them():
    text = str(RESOURCES["PrivateRole"]["Properties"]["Policies"])
    assert "s3:PutObject" in text and "Delete" not in text and "GetObject" not in text and "s3:*" not in text
