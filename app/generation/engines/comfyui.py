import json
from time import monotonic, sleep
from typing import Any
from urllib.parse import quote

import requests

from app.utils.translation import err


class ComfyUIError(Exception):
    pass


class ComfyUIClient:
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")

    def import_workflow(
        self, source: str, parameters: dict[str, Any]
    ) -> dict[str, Any]:
        try:
            document = json.loads(source)
        except json.JSONDecodeError as e:
            msg = err("comfyui_workflow_invalid_json").format(details=e)
            raise ComfyUIError(msg) from e

        if not isinstance(document, dict):
            raise ComfyUIError(err("comfyui_workflow_invalid_graph"))

        workflow = document.get("workflow")
        bindings = document.get("bindings")

        if (
            not isinstance(workflow, dict)
            or not workflow
            or any(
                not isinstance(node, dict) or not isinstance(node.get("inputs"), dict)
                for node in workflow.values()
            )
        ):
            raise ComfyUIError(err("comfyui_workflow_invalid_graph"))

        if not isinstance(bindings, dict):
            raise ComfyUIError(err("comfyui_workflow_invalid_bindings"))

        for parameter in parameters:
            if parameter not in bindings:
                msg = err("comfyui_workflow_binding_required").format(
                    parameter=parameter
                )
                raise ComfyUIError(msg)

        self._apply_bindings(workflow, bindings, parameters)
        return workflow

    @staticmethod
    def _apply_bindings(
        workflow: dict[str, Any],
        bindings: dict[str, Any],
        parameters: dict[str, Any],
    ) -> None:
        used_targets: set[tuple[str, str]] = set()

        for parameter, binding in bindings.items():
            if parameter not in parameters:
                msg = err("comfyui_workflow_parameter_missing").format(
                    parameter=parameter
                )
                raise ComfyUIError(msg)

            match binding:
                case {"node": str(node_id), "input": str(input_name)} if (
                    node_id and input_name
                ):
                    pass
                case _:
                    msg = err("comfyui_workflow_invalid_binding").format(
                        parameter=parameter
                    )
                    raise ComfyUIError(msg)

            inputs = workflow.get(node_id, {}).get("inputs", {})

            if input_name not in inputs:
                msg = err("comfyui_workflow_binding_target_missing").format(
                    parameter=parameter, node=node_id, input=input_name
                )
                raise ComfyUIError(msg)

            target = (node_id, input_name)

            if target in used_targets:
                msg = err("comfyui_workflow_duplicate_binding_target").format(
                    node=node_id, input=input_name
                )
                raise ComfyUIError(msg)

            used_targets.add(target)
            inputs[input_name] = parameters[parameter]

    def run_workflow(
        self, workflow: dict[str, Any], *, timeout: float
    ) -> dict[str, Any]:
        deadline = monotonic() + timeout

        with requests.Session() as session:
            submission = self._read_json(
                session.post(
                    f"{self.base_url}/prompt",
                    json={"prompt": workflow},
                    timeout=timeout,
                )
            )
            prompt_id = submission.get("prompt_id")

            if not isinstance(prompt_id, str) or not prompt_id:
                msg = "ComfyUI returned no prompt ID"
                raise ComfyUIError(msg)

            history_url = f"{self.base_url}/history/{quote(prompt_id, safe='')}"

            while (remaining := deadline - monotonic()) > 0:
                history = self._read_json(session.get(history_url, timeout=remaining))

                if prompt_id in history and monotonic() < deadline:
                    return self._read_outputs(history[prompt_id])

                sleep(max(0.0, min(1.0, deadline - monotonic())))

        msg = "ComfyUI workflow timed out"
        raise TimeoutError(msg)

    def download_file(self, file: dict[str, Any], *, timeout: float) -> bytes:
        response = requests.get(
            f"{self.base_url}/view",
            params={
                "filename": file["filename"],
                "subfolder": file.get("subfolder", ""),
                "type": file.get("type", "output"),
            },
            timeout=timeout,
        )
        response.raise_for_status()
        return response.content

    @staticmethod
    def _read_json(response: requests.Response) -> dict[str, Any]:
        try:
            response.raise_for_status()
        except requests.HTTPError as e:
            msg = f"{e}\n{response.text}"
            raise ComfyUIError(msg) from e

        try:
            data = response.json()
        except requests.JSONDecodeError as e:
            msg = "ComfyUI returned invalid JSON"
            raise ComfyUIError(msg) from e

        if not isinstance(data, dict):
            msg = "ComfyUI returned an unexpected response"
            raise ComfyUIError(msg)

        return data

    @staticmethod
    def _read_outputs(job: object) -> dict[str, Any]:
        if not isinstance(job, dict):
            msg = "ComfyUI returned an invalid history entry"
            raise ComfyUIError(msg)

        status = job.get("status")

        if isinstance(status, dict) and status.get("status_str") == "error":
            for event in status.get("messages", []):
                match event:
                    case ["execution_error", {"exception_message": str(detail)}] if (
                        detail
                    ):
                        raise ComfyUIError(detail)
                    case ["execution_interrupted", _]:
                        msg = "ComfyUI workflow was interrupted"
                        raise ComfyUIError(msg)

            msg = "ComfyUI workflow failed"
            raise ComfyUIError(msg)

        outputs = job.get("outputs")

        if not isinstance(outputs, dict):
            msg = "ComfyUI returned invalid workflow outputs"
            raise ComfyUIError(msg)

        return outputs
