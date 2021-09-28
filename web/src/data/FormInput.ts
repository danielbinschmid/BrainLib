import { FormType } from "./FormType"

/**
 * Interface of a from input and control.
 * 
 * @property name: / id of the input form
 * @property type: type of the input form
 * @property model: v-model of the form input
 * @property visible: hide and show form input
 * @property parent: if true: the form input has children / other form inputs depending on it
 * @property depends: the parent / form input on witch it depends
 * @property condition: the condition / selected value of the parent / depending form input
 * @property label (optional): label of the input (available for all form inputs)
 * @property items (optional): available options (items) of "autocomplete" and "checkbox-group"
 * @property value (optional): value of the form input (available for "checkbox", "checkbox-group" and "radio")
 * @property min (optional): minimum value of "slider"
 * @property max (optional): maximum of "slider"
 */
export interface IFormInput {
    name: string;
    type: FormType;
    model: string | number | boolean | string[] | number[] | boolean[] | null;
    visible: boolean;
    parent: boolean;
    depends: string | null;
    condition: string | boolean | number | null;
    label?: string;
    items?: (string | number | boolean | string[] | number[] | boolean[])[];
    value?: string | number | boolean | string[] | number[] | boolean[];
    min?: number;
    max?: number;
    required?: boolean;
}

/**
 * Checks whether the visibility is undefined.
 * 
 * @param visible is being checked
 * @returns true if visible is undefined else value of visible itself
 */
function isVisibleUndefined(visible: boolean | undefined): boolean {
    return typeof (visible) == "boolean" ? visible : true;
}

/**
 * Checks if required is defined.
 * 
 * @param required which is checked 
 * @returns false if required is undefined, else the value of required itself
 */
function isRequiredDefined(required: boolean | undefined): boolean {
    return typeof (required) != "undefined" ? required : false;
}

/**
 * Generates a autocomplete form input.
 * 
 * @param name /id of the autocomplete
 * @param items whit which the autocomplete should be filled with
 * @param visible (optional) in the Web UI if true, else not
 * @param required (optional) autocomplete input
 * @returns the IFormInput for the type autocomplete
 */
export function generateAutocomplete(name: string, items: (string | number | boolean | string[] | number[] | boolean[])[], visible?: boolean, required?: boolean): IFormInput {
    return {
        name: name,
        type: FormType.AUTOCOMPLETE,
        model: null,
        visible: isVisibleUndefined(visible),
        parent: false,
        depends: null,
        condition: null,
        label: name,
        items: items,
        required: isRequiredDefined(required),
    }
}

/**
 * Generates a autocomplete form input for multiple selections.
 * 
 * @param name /id of the autocomplete
 * @param items whit which the autocomplete should be filled with
 * @param visible (optional) in the Web UI if true, else not
 * @param required (optional) autocomplete with multiple selections
 * @returns the IFormInput for the type autocomplete
 */
export function generateAutocompleteChips(name: string, items: (string | number | boolean | string[] | number[] | boolean[])[], visible?: boolean, required?: boolean): IFormInput {
    return {
        name: name,
        type: FormType.AUTOCOMPLETE_CHIPS,
        model: [],
        visible: isVisibleUndefined(visible),
        parent: false,
        depends: null,
        condition: null,
        label: name,
        items: items,
        required: isRequiredDefined(required),
    }
}

/**
 * Generates a checkbox form input.
 * 
 * @param name /id of the checkbox
 * @param visible (optional) in the Web UI if true, else not 
 * @returns the IFormInput for the type checkbox
 */
export function generateCheckbox(name: string, visible?: boolean): IFormInput {
    return {
        name: name,
        type: FormType.CHECKBOX,
        model: "",
        visible: isVisibleUndefined(visible),
        parent: false,
        depends: null,
        condition: null,
        label: name,
        value: name,
    }
}

/**
 * Generates a group of checkboxes.
 * 
 * @param name /id of the checkbox group
 * @param items are the members of the checkbox group
 * @param visible (optional) in the Web UI if true, else not
 * @returns the IFormInput for the type checkbox group
 */
export function generateCheckboxGroup(name: string, items: (string | number | boolean | string[] | number[] | boolean[])[], visible?: boolean): IFormInput {
    return {
        name: name,
        type: FormType.CHECKBOX_GROUP,
        model: [],
        visible: isVisibleUndefined(visible),
        parent: false,
        depends: null,
        condition: null,
        items: items,
    }
}

/**
 * Generates a text field form input.
 * 
 * @param name /id of the text field
 * @param visible (optional) in the Web UI if true, else not
 * @param required (optional) text field
 * @returns the IFormInput for the type text field
 */
export function generateTextField(name: string, visible?: boolean, required?: boolean): IFormInput {
    return {
        name: name,
        type: FormType.TEXT,
        model: "",
        visible: isVisibleUndefined(visible),
        parent: false,
        depends: null,
        condition: null,
        label: name,
        required: isRequiredDefined(required),
    }
}

/**
 * Generate a textarea form input.
 * 
 * @param name /id of the textarea
 * @param visible (optional) in the Web UI if true, else not
 * @param required (optional) textarea
 * @returns the IFormInput for the type textarea
 */
export function generateTextarea(name: string, visible?: boolean, required?: boolean): IFormInput {
    return {
        name: name,
        type: FormType.TEXTAREA,
        model: "",
        visible: isVisibleUndefined(visible),
        parent: false,
        depends: null,
        condition: null,
        label: name,
        required: isRequiredDefined(required),
    }
}

/**
 * Generates a group of radio buttons.
 * 
 * @param name /id of the radio button group
 * @param items are the members of the radio button group
 * @param visible (optional) in the Web UI if true, else not
 * @returns the IFormInput for the type radio
 */
export function generateRadioButtonGroup(name: string, items: (string | number | boolean | string[] | number[] | boolean[])[], visible?: boolean): IFormInput {
    return {
        name: name,
        type: FormType.RADIO,
        model: "",
        visible: isVisibleUndefined(visible),
        parent: false,
        depends: null,
        condition: null,
        items: items,
    }
}

/**
 * Generate a slider form input.
 * 
 * @param name /id of the slider
 * @param min value of the slider limit
 * @param max value of the slider limit
 * @param visible (optional) in the Web UI if true, else not
 * @returns the IFormInput for the type slider
 */
export function generateSlider(name: string, min: number, max: number, visible?: boolean): IFormInput {
    return {
        name: name,
        type: FormType.SLIDER,
        model: "",
        visible: isVisibleUndefined(visible),
        parent: false,
        depends: null,
        condition: null,
        label: name,
        min: min,
        max: max,
    }
}

/**
 * Generate a switch input.
 * 
 * @param name /id of the switch
 * @param visible (optional) in the Web UI if true, else not
 * @returns the IFormInput for the type switch
 */
export function generateSwitch(name: string, visible?: boolean): IFormInput {
    return {
        name: name,
        type: FormType.SWITCH,
        model: "",
        visible: isVisibleUndefined(visible),
        parent: false,
        depends: null,
        condition: null,
        label: name,
    }
}

/**
 * Change the visibility of the form input in the Web UI to visible.
 * 
 * @param input which should be shown in the form (again)
 */
export function showFormInput(input: IFormInput): void {
    input.visible = true;
}

/**
 * Change the visibility of the form input in the Web UI to hidden.
 * 
 * @param input which should be hidden in the form
 */
export function hideFormInput(input: IFormInput): void {
    input.visible = false;
}

/**
 * Set a one way connection between parent and child form input. (Parent form input can influence 
 * child form input, depending on its current value.)
 * 
 * @param parent form input, which should be connected to a child form input
 * @param child form input, which depends on the parent form input
 * @param condition which the parent has to fulfill to influence the child input
 */
export function connectFormInputs(parent: IFormInput, child: IFormInput, condition: string | boolean | number | null): void {
    parent.parent = true;
    child.depends = parent.name;
    child.condition = condition;
}

/**
 * Overrides the old label of the form input with the new specified label.
 * 
 * @param input which label should be changed
 * @param label which the form inputs old label should be overridden with
 */
export function setLabel(input: IFormInput, label: string): void {
    input.label = label;
}

/**
 * Set new (min and max) limits for the slider.
 * 
 * @param input of type slider which limits (min and max) should be changed
 * @param min value of the new limit of the slider
 * @param max value of the new limit of the slider
 */
export function setSliderLimits(input: IFormInput, min: number, max: number): void {
    if (input.type == FormType.SLIDER) {
        input.min = min;
        input.max = max;
    }
}

/**
 * Set a new minimum for the slider.
 * 
 * @param input of the type slider which minimum limit should be changed
 * @param min value of the new limit of the slider
 */
export function setSliderMin(input: IFormInput, min: number): void {
    if (input.type == FormType.SLIDER) {
        input.min = min;
    }
}

/**
 * Set a new maximum for the slider.
 * 
 * @param input of the type slider which maximum limit should be changed
 * @param max value of the new limit of the slider
 */
export function setSliderMax(input: IFormInput, max: number): void {
    if (input.type == FormType.SLIDER) {
        input.max = max;
    }
}

/**
 * Set a new value for the form input.
 * 
 * @param input which value should be changed
 * @param value of the new value of the form input
 */
export function setValue(input: IFormInput, value: string | number | boolean | string[] | number[] | boolean[]): void {
    input.value = value;
}

/**
 * Set new required for the form input.
 * 
 * @param input which required should be set
 * @param required form input
 */
export function setRequired(input: IFormInput, required: boolean): void {
    input.required = required;
}

/**
  * Change the visibility of the corresponding child form inputs.
  *
  * @param parent of the child form inputs
  * @param formInputs 
  */
export function changeChildVisibility(parent: IFormInput, formInputs: { default: IFormInput[], otherMetrics: IFormInput[], optionals: IFormInput[]}): void {
    const childInputs: IFormInput[] = getChildInputs(parent, formInputs);

    if (childInputs.length > 0) {
        for (const input of childInputs) {
            if (input.condition == parent.model && input.condition != null) {
                input.visible = true;
            } else {
                input.visible = false;
            }
        }
    }

}

/**
 * Get the child form inputs of the parent.
 *
 * @param parent of the child form inputs
 * @returns the IFormInput list of child form inputs
 */
export function getChildInputs(parent: IFormInput, formInputs: { default: IFormInput[], otherMetrics: IFormInput[], optionals: IFormInput[] }): IFormInput[] {
    if (parent.parent) {
        let childInputs: IFormInput[] = getFormInputByDepends(
            formInputs.optionals,
            parent.name
        );
        if (childInputs.length > 0) {
            return childInputs;
        } else {
            childInputs = getFormInputByDepends(
                formInputs.default,
                parent.name
            );
            if (childInputs.length > 0) {
                return childInputs;
            } else {
                return getFormInputByDepends(
                    formInputs.otherMetrics,
                    parent.name
                );
            }
        }
    } else {
        return [];
    }
}

/**
 * Get a specific form input by name.
 *
 * @param inputs the available form inputs and controls
 * @param name the name of the form input to get
 * @returns the IFormInput or null if there is none with this name
 */
export function getFormInput(
    inputs: IFormInput[],
    name: string
): IFormInput | null {
    for (const input of inputs) {
        if (input.name == name) {
            return input;
        }
    }
    return null;
}

/**
 * Get a specific form input by depends.
 * ("depends" is the form input / parent on which
 * the other form input / child depends on. This input form / parent
 * has an impact on the other input form / child which depends on it.)
 *
 * @param inputs the available form inputs and controls
 * @param depends on a specific form input
 * @returns the list of IFormInput / Children
 */
export function getFormInputByDepends(
    inputs: IFormInput[],
    depends: string | null
): IFormInput[] {
    const formInput: IFormInput[] = [];
    for (const input of inputs) {
        if (input.depends == depends && input.depends != null) {
            formInput.push(input);
        }
    }
    return formInput;
}
