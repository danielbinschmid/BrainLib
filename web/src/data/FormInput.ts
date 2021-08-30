import { FormType } from "@/components/FormType";

/**
 * Interface of a from input and control.
 */
export interface IFormInput {
    name: string;
    type: FormType;
    default: boolean; //true: is default form input, false: corresponds to other metrics 
    model: string | number | boolean | string[] | number[] | boolean[]; //v-model of the form input
    visible: boolean; //hide and show form input
    parent: boolean; //if true: the form input has children / other form inputs depending on it
    depends: string | null; //the parent / form input on witch it depends
    condition: string | null; //the condition / selected value of the parent / depending form input
    label?: string | string[]; //all form inputs
    items?: string[] | number[] | boolean[]; //items of "autocomplete" and "checkbox-group"
    value?: string | number | boolean | string[] | number[] | boolean[]; //"checkbox"
    min?: number; //min of "slider"
    max?: number; //max of "slider"
}