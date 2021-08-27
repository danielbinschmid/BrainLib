import { FormType } from "@/components/FormType";

/**
 * Interface of a from input and control.
 */
export interface IFormInput {
    type: FormType;
    label?: string;
    items?: string[];
}