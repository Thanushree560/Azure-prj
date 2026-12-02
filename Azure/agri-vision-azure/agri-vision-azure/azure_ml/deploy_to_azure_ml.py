"""Deploy the trained MobileNetV2 model to an Azure ML Managed Online Endpoint (SDK v2)."""

from __future__ import annotations

import argparse
from pathlib import Path


def deploy(
    subscription_id: str,
    resource_group: str,
    workspace_name: str,
    model_path: Path,
    endpoint_name: str,
    deployment_name: str,
) -> None:
    from azure.ai.ml import MLClient  # type: ignore
    from azure.ai.ml.entities import (  # type: ignore
        CodeConfiguration,
        Environment,
        ManagedOnlineDeployment,
        ManagedOnlineEndpoint,
        Model,
    )
    from azure.identity import DefaultAzureCredential  # type: ignore

    ml_client = MLClient(
        DefaultAzureCredential(),
        subscription_id=subscription_id,
        resource_group_name=resource_group,
        workspace_name=workspace_name,
    )

    registered_model = ml_client.models.create_or_update(
        Model(
            name="agrivision-mobilenetv2",
            path=str(model_path),
            description="MobileNetV2 12-class crop leaf disease classifier (Tomato, Potato, Corn)",
            type="custom_model",
        )
    )

    endpoint = ManagedOnlineEndpoint(
        name=endpoint_name,
        description="AgriVision Azure Crop Disease Identification Online Endpoint",
        auth_mode="key",
    )
    ml_client.online_endpoints.begin_create_or_update(endpoint).result()

    env = Environment(
        name="agrivision-tf-inference",
        conda_file=str(Path(__file__).parent / "conda_env.yml"),
        image="mcr.microsoft.com/azureml/openmpi4.1.0-ubuntu22.04:latest",
    )

    deployment = ManagedOnlineDeployment(
        name=deployment_name,
        endpoint_name=endpoint_name,
        model=registered_model,
        environment=env,
        code_configuration=CodeConfiguration(
            code=str(Path(__file__).parent),
            scoring_script="score.py",
        ),
        instance_type="Standard_DS2_v2",
        instance_count=1,
    )
    ml_client.online_deployments.begin_create_or_update(deployment).result()

    endpoint.traffic = {deployment_name: 100}
    ml_client.online_endpoints.begin_create_or_update(endpoint).result()

    ep_details = ml_client.online_endpoints.get(endpoint_name)
    keys = ml_client.online_endpoints.get_keys(endpoint_name)
    print(f"Endpoint URI: {ep_details.scoring_uri}")
    print(f"Primary Key:  {keys.primary_key}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--subscription_id", required=True)
    parser.add_argument("--resource_group", required=True)
    parser.add_argument("--workspace_name", required=True)
    parser.add_argument("--model_path", type=Path, default=Path("./outputs/model"))
    parser.add_argument("--endpoint_name", default="agrivision-crop-endpoint")
    parser.add_argument("--deployment_name", default="mobilenetv2-crop-disease-v1")
    args = parser.parse_args()
    deploy(**vars(args))
