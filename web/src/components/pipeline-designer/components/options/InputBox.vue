<template>
    <v-text-field
        label="default value"
        :value="value"
        :prefix="isList ? '[' : ''"
        :suffix="isList ? ']' : ''"
        v-model="textValue"
        :rules="[formatRule]"
    ></v-text-field>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
@Component({
    name: "input-box",
    components: {},
})
export default class InputBox extends Vue {

    @Prop({ default: "str" })
    private paramType!:
        | "str"
        | "int"
        | "float"
        | "bool"
        | "List[str]"
        | "List[int]"
        | "List[float]"
        | "List[bool]";

    @Prop()
    private value!: any;

    private textValue = "";

    private get isList(): boolean {
        return this.paramType.startsWith("List[");
    }

    @Watch("textValue")
    private onTextValueChanged(): void {
        this.$emit("input", this.stringToValue(this.textValue));
    }

    mounted(): void {
        this.onParamTypeChanged();
        this.onValueChanged();
    }

    @Watch("value")
    private onValueChanged(): void {
        if (this.value != undefined) {
            this.textValue = this.valueToString(this.value);
        } else {
            this.textValue = "";
        }
    }

    @Watch("paramType")
    private onParamTypeChanged(): void {
        if (!this.hasCorrectFormat(this.textValue)) {
            this.textValue = ""
        }
    }

    private hasCorrectFormat(value: string): boolean {
        return !value || this.formatRule(value) === true;
    }

    private formatRule(value: string): string | boolean {
        switch (this.paramType) {
            case "int": {
                const pattern = /^(([+-]?)(([1-9])([0-9])*)|0)$/;
                return pattern.test(value) || "Invalid int. Use only numbers";
            }
            case "float": {
                const pattern =
                    /^(([+-]?)(([1-9])([0-9])*)|0)((\.([0-9])+)?)+$/;
                return (
                    pattern.test(value) ||
                    "Invalid int. Use only floating point values. E.g. 0.1"
                );
            }
            case "str": {
                const pattern = /^([^])*$/;
                return (
                    pattern.test(value) ||
                    "Invalid string. Use only unicode characters"
                );
            }
            case "bool": {
                const pattern = /^(T|F|true|false|True|False|0|1)$/;
                return pattern.test(value) || "E.g. T for true, F for false";
            }
            case "List[int]": {
                const pattern =
                    /^((([+-]?)(([1-9])([0-9])*)|0)((\s)*,(\s)*(([+-]?)(([1-9])([0-9])*)|0))*)?$/;
                return pattern.test(value) || "Invalid int list element.";
            }
            case "List[float]": {
                const pattern =
                    /^((([+-]?)(([1-9])([0-9])*)|0)((\.([0-9])+)?)+((\s)*,(\s)*(([+-]?)(([1-9])([0-9])*)|0)((\.([0-9])+)?)+)*)?$/;
                return (
                    pattern.test(value) ||
                    "Invalid float list element. E.g. 0.1"
                );
            }
            case "List[str]": {
                const pattern = /^(("([^"])*")((\s)*,(\s)*("([^"])*"))*)?$/;
                return (
                    pattern.test(value) ||
                    "Invalid string list element. Use only unicode characters"
                );
            }
            case "List[bool]": {
                const pattern =
                    /^((T|F|true|false|True|False|0|1)((\s)*,(\s)*(T|F|true|false|True|False|0|1))*)?$/;
                return (
                    pattern.test(value) ||
                    "Invalid boolean list element. T for true, F for false."
                );
            }
        }
    }

    /**
     * Converts a value to a string
     */
    private valueToString(value: any) {
        switch(this.paramType) {
            case "str": {
                return value;
            }
            case "bool": {
                return value ? "true" : "false";
            }
            case "int": {
                return value.toString();
            }
            case "float": {
                return value.toString();
            }
            case "List[str]": {
                return value.map((item: string) => `"${item}"`).join(", ");
            }
            case "List[int]": {
                return value.map((item: number) => item.toString()).join(", ");
            }
            case "List[float]": {
                return value.map((item: number) => item.toString()).join(", ");
            }
            case "List[bool]": {
                return value.map((item: boolean) => item ? "true" : "false").join(", ");
            }
        }
    }

    private stringToValue(value: string): any {
        if (this.hasCorrectFormat(value) && value) {
            const boolPattern = /^\s*(true|t|1)\s*$/i;
            switch(this.paramType) {
                case "str": {
                    return value;
                }
                case "bool": {
                    return boolPattern.test(value);
                }
                case "int": {
                    return Number.parseInt(value);
                }
                case "float": {
                    return Number.parseFloat(value);
                }
                case "List[str]": {
                    value = value.replace(/^\s*"/, "");
                    value = value.replace(/"\s*$/, "");
                    return value.split(/"\s*,\s*"/);
                }
                case "List[int]": {
                    return value.split(",").map(Number.parseInt);
                }
                case "List[float]": {
                    return value.split(",").map(Number.parseFloat);
                }
                case "List[bool]": {
                    return value.split(",").map(boolPattern.test);
                }
            }
        } else {
            return null;
        }
    }
}
</script>