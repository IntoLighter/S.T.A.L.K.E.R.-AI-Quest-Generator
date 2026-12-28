<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE TS>
<TS version="2.1" language="en">
<context>
    <name></name>
    <message>
        <source>configurator_text_model_not_set</source>
        <translation type="vanished">Cannot start the configurator. Text model is not set.</translation>
    </message>
    <message>
        <location filename="../../generation/workers/base.py" line="335"/>
        <source>quest_id_generation_failed</source>
        <translation>Failed to generate quest ID. Using fallback.</translation>
    </message>
    <message>
        <location filename="../../generation/workers/base.py" line="348"/>
        <source>text_server_connection_failed</source>
        <translation>Connection error. Check that the text generation program is running.</translation>
    </message>
    <message>
        <location filename="../../generation/workers/base.py" line="353"/>
        <source>text_generation_failed</source>
        <translation>Text generation error. Check the generation program output.</translation>
    </message>
    <message>
        <location filename="../../generation/workers/base.py" line="373"/>
        <source>metadata_json_invalid</source>
        <translation>Invalid quest metadata. Check the JSON, add at least one objective, and fill in the title and description for the quest and every objective.</translation>
    </message>
    <message>
        <location filename="../../generation/workers/base.py" line="375"/>
        <source>dialog_plan_json_invalid</source>
        <translation>The model returned an invalid dialog plan.</translation>
    </message>
    <message>
        <location filename="../../generation/workers/base.py" line="377"/>
        <source>dialog_json_invalid</source>
        <translation>The model returned an invalid dialog.</translation>
    </message>
    <message>
        <location filename="../../generation/workers/base.py" line="360"/>
        <source>image_generation_failed</source>
        <translation>Image generation error.</translation>
    </message>
    <message>
        <location filename="../../generation/workers/base.py" line="386"/>
        <source>json_validation_retry</source>
        <translation>Generation is retrying automatically. Retry {retry} of {limit}.</translation>
    </message>
    <message>
        <location filename="../../generation/workers/base.py" line="404"/>
        <source>files_saving_failed</source>
        <translation>Errors while saving files</translation>
    </message>
    <message>
        <location filename="../../ui/windows/configurator/main.py" line="99"/>
        <source>generation_empty</source>
        <translation>Cannot start an empty generation.</translation>
    </message>
    <message>
        <location filename="../../ui/windows/configurator/main.py" line="107"/>
        <source>metadata_without_concept</source>
        <translation>Cannot generate metadata without a concept.</translation>
    </message>
    <message>
        <location filename="../../ui/windows/configurator/main.py" line="115"/>
        <source>icon_prompt_without_concept</source>
        <translation>Cannot generate an icon prompt without a concept.</translation>
    </message>
    <message>
        <location filename="../../generation/workers/base.py" line="231"/>
        <location filename="../../ui/windows/configurator/main.py" line="121"/>
        <source>dialogs_without_concept</source>
        <translation>Enter a quest concept or enable concept generation to generate dialogs.</translation>
    </message>
    <message>
        <location filename="../../ui/windows/exception/main.py" line="17"/>
        <source>unexpected_error</source>
        <translation>An unexpected error occurred</translation>
    </message>
    <message>
        <location filename="../../generation/stages/base.py" line="31"/>
        <location filename="../../generation/workers/base.py" line="330"/>
        <location filename="../../ui/windows/configurator/main.py" line="128"/>
        <location filename="../../ui/windows/main/widget.py" line="141"/>
        <source>generation_text_model_not_set</source>
        <translation>Cannot start generation. Text model is not set.</translation>
    </message>
    <message>
        <location filename="../../ui/windows/main/widget.py" line="148"/>
        <source>generation_concept_disabled</source>
        <translation>Cannot start generation. Concept generation is disabled.</translation>
    </message>
    <message>
        <location filename="../../ui/windows/preferences/tabs/model/provider.py" line="83"/>
        <source>text_provider_name_required</source>
        <translation>Enter a provider name.</translation>
    </message>
    <message>
        <location filename="../../ui/windows/preferences/tabs/model/provider.py" line="86"/>
        <source>text_provider_name_duplicate</source>
        <translation>A provider with this name already exists.</translation>
    </message>
    <message>
        <location filename="../../ui/windows/preferences/tabs/model/provider.py" line="66"/>
        <location filename="../../ui/windows/preferences/tabs/model/provider.py" line="91"/>
        <location filename="../../ui/windows/preferences/tabs/model/provider.py" line="112"/>
        <source>text_provider_url_invalid</source>
        <translation>Enter a valid HTTP or HTTPS API URL.</translation>
    </message>
    <message>
        <location filename="../../ui/windows/preferences/tabs/model/provider.py" line="65"/>
        <location filename="../../ui/windows/preferences/tabs/model/provider.py" line="128"/>
        <source>text_provider_connection_failed</source>
        <translation>Could not connect. Check the API URL and key.</translation>
    </message>
    <message>
        <location filename="../../ui/windows/preferences/tabs/model/main.py" line="147"/>
        <source>text_provider_models_unavailable</source>
        <translation>Could not load models.</translation>
    </message>
    <message>
        <location filename="../../config/prompt_templates/repository.py" line="26"/>
        <source>prompt_templates_read_failed</source>
        <translation>Could not read the prompt templates file.</translation>
    </message>
    <message>
        <location filename="../../config/prompt_templates/repository.py" line="32"/>
        <location filename="../../config/prompt_templates/repository.py" line="41"/>
        <location filename="../../config/prompt_templates/repository.py" line="72"/>
        <source>prompt_template_missing</source>
        <translation>This template no longer exists.</translation>
    </message>
    <message>
        <location filename="../../config/prompt_templates/repository.py" line="57"/>
        <source>prompt_template_name_required</source>
        <translation>Enter a template name.</translation>
    </message>
    <message>
        <location filename="../../config/prompt_templates/repository.py" line="59"/>
        <source>prompt_template_name_duplicate</source>
        <translation>A template with this name already exists.</translation>
    </message>
    <message>
        <location filename="../../config/prompt_templates/repository.py" line="66"/>
        <location filename="../../config/prompt_templates/repository.py" line="80"/>
        <location filename="../../config/prompt_templates/repository.py" line="83"/>
        <location filename="../../config/prompt_templates/repository.py" line="85"/>
        <source>prompt_templates_write_failed</source>
        <translation>Could not save the prompt templates file.</translation>
    </message>
    <message>
        <location filename="../../ui/widgets/prompt/edit.py" line="32"/>
        <source>prompt_template_text_required</source>
        <translation>Enter the prompt text.</translation>
    </message>
    <message>
        <location filename="../../ui/windows/preferences/main.py" line="73"/>
        <source>preferences_write_failed</source>
        <translation>Could not save settings. Your changes are still in this window.</translation>
    </message>
    <message>
        <location filename="../../generation/engines/image/main.py" line="30"/>
        <source>icon_workflow_timed_out</source>
        <translation>ComfyUI did not finish generating the icon within {seconds:g} seconds.</translation>
    </message>
    <message>
        <location filename="../../generation/engines/text/main.py" line="35"/>
        <location filename="../../generation/engines/text/main.py" line="88"/>
        <source>text_response_empty</source>
        <translation>The model returned no text.</translation>
    </message>
    <message>
        <location filename="../../generation/engines/text/main.py" line="39"/>
        <location filename="../../generation/engines/text/main.py" line="69"/>
        <source>text_response_refused</source>
        <translation>The model refused to respond.</translation>
    </message>
    <message>
        <location filename="../../generation/engines/text/main.py" line="90"/>
        <source>text_response_truncated</source>
        <translation>Generation reached the token limit. The response is incomplete.</translation>
    </message>
    <message>
        <location filename="../../generation/engines/text/main.py" line="92"/>
        <source>text_response_incomplete</source>
        <translation>The response ended without a completion status.</translation>
    </message>
    <message>
        <location filename="../../generation/engines/text/main.py" line="94"/>
        <source>text_response_unexpected_finish</source>
        <translation>The model ended generation with status {reason}.</translation>
    </message>
    <message>
        <location filename="../../ui/windows/preferences/recovery.py" line="14"/>
        <source>preferences_recovered</source>
        <translation>Could not load the preferences file. This can happen after an application update.

A new preferences.json file was created with default settings. A copy of the previous file was saved as “{backup}”.</translation>
    </message>
    <message>
        <location filename="../../ui/windows/preferences/recovery.py" line="16"/>
        <source>preferences_recovery_failed</source>
        <translation>Could not read or restore the preferences file. The application will start with default settings. Check that you can access the preferences folder.</translation>
    </message>
    <message>
        <location filename="../../generation/engines/comfyui.py" line="25"/>
        <source>comfyui_workflow_invalid_json</source>
        <translation>The workflow contains invalid JSON. {details}</translation>
    </message>
    <message>
        <location filename="../../generation/engines/comfyui.py" line="29"/>
        <location filename="../../generation/engines/comfyui.py" line="42"/>
        <source>comfyui_workflow_invalid_graph</source>
        <translation>Place the ComfyUI API-format graph in the workflow field of the JSON document.</translation>
    </message>
    <message>
        <location filename="../../generation/engines/comfyui.py" line="45"/>
        <source>comfyui_workflow_invalid_bindings</source>
        <translation>Add a bindings object to the workflow JSON.</translation>
    </message>
    <message>
        <location filename="../../generation/engines/comfyui.py" line="49"/>
        <source>comfyui_workflow_binding_required</source>
        <translation>Add an entry for “{parameter}” to the bindings object.</translation>
    </message>
    <message>
        <location filename="../../generation/engines/comfyui.py" line="67"/>
        <source>comfyui_workflow_parameter_missing</source>
        <translation>No value was provided for the workflow parameter “{parameter}”.</translation>
    </message>
    <message>
        <location filename="../../generation/engines/comfyui.py" line="78"/>
        <source>comfyui_workflow_invalid_binding</source>
        <translation>The binding for “{parameter}” must specify a node ID and an input name as strings.</translation>
    </message>
    <message>
        <location filename="../../generation/engines/comfyui.py" line="86"/>
        <source>comfyui_workflow_binding_target_missing</source>
        <translation>The binding for “{parameter}” refers to a missing input “{input}” on node “{node}”.</translation>
    </message>
    <message>
        <location filename="../../generation/engines/comfyui.py" line="94"/>
        <source>comfyui_workflow_duplicate_binding_target</source>
        <translation>Multiple parameters are bound to input “{input}” on node “{node}”.</translation>
    </message>
</context>
</TS>
