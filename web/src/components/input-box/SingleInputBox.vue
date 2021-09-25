<template>
    <div>
        <v-text-field
            v-if="paramType != 'bool'"
            :label="label"
            v-model="textValue"
            :clearable="clearable"
            :prepend-icon="prependIcon"
            :error="manualError"
            :rules="[!manualError || 'Required']"
            :disabled="disabled"
            :filled="filled"
            @keydown.enter="$emit('submit')"
        />
        <v-select
            v-else
            :items="['True', 'False']"
            :label="label"
            v-model="textValue"
            :clearable="clearable"
            :prepend-icon="prependIcon"
            :error="manualError"
            :rules="[!manualError || 'Required']"
            :disabled="disabled"
            :filled="filled"
        />
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";

@Component({
    name: "input-box",
    components: {},
})
export default class InputBox extends Vue {

    /**
     * Type of the param, no list types allowed
     */
    @Prop({ type: String })
    public paramType!:
        | "str"
        | "int"
        | "float"
        | "bool";

    /**
     * Value of the param
     */
    @Prop()
    public value!: any;

    /**
     * If true, the clear icon is displayed
     */
    @Prop({ type: Boolean, default: false})
    public clearable!: boolean;

    /**
     * If true, text boxes are displayed as filled
     */
    @Prop({ type: Boolean, default: false})
    public filled!: boolean;

    /**
     * Optional prepend icon
     */
    @Prop({default: null})
    public prependIcon!: string | null;

    /**
     * Optional label
     */
    @Prop({default: null})
    public label!: string | null;

    /**
     * Is the input value required
     */
    @Prop({ type: Boolean, default: false })
    public required!: boolean;

    /**
     * If true, invalid values (list with null entries and null entries) are also emitted
     */
    @Prop({ type: Boolean, default: false})
    public allowInvalid!: boolean;

    /**
     * If true, input is disabled
     */
    @Prop({ type: Boolean, default: false})
    public disabled!: boolean;

    /**
     * Value as string
     */
    private textValue = " ";

    /**
     * manual error if input is invalid
     */
    private get manualError(): boolean {
        return this.required && this.paramType != "str" && !this.textValue;
    }

    /**
     * Watches for textValue changes, updates the value based on type
     * Removes invalid characters
     * Emits input event
     * 
     * @param newValue the new value
     * @param oldValue the old value
     * @param emitIfEmpty if true, input is emmited even if textValue is empty
     */
    @Watch("textValue")
    private async onTextValueChanged(newValue: string, oldValue: string, emitIfEmpty = false): Promise<void> {
        if (newValue) {
            if (this.paramType == "int") {
                if (!/^[0-9]*$/.test(newValue)) {
                    await this.$nextTick();
                    this.textValue = newValue.replaceAll(/[^0-9]/g, "");
                }
            } else if (this.paramType == "float") {
                if(!/^[0-9]*\.?[0-9]*$/.test(newValue)) {
                    await this.$nextTick();
                    let count = 0;
                    this.textValue = newValue.replaceAll(/[^.0-9]/g, "")
                        .replaceAll(/\./g, match => ++count > 1 ? "" : match);
                }
            } else if (this.paramType == "bool") {
                if (newValue != "True" && newValue != "False") {
                    await this.$nextTick();
                    if (/^t|true|1$/i.test(newValue)) {
                        this.textValue = "True";
                    } else if (/^f|false|0$/i.test(newValue)) {
                        this.textValue = "False";
                    } else {
                        this.textValue = "";
                    }
                }
            }
        }
        if (this.textValue !== oldValue && (this.textValue != "" || emitIfEmpty || !this.required || this.allowInvalid)) {
            this.$emit("input", this.stringToValue(this.textValue));
        }
    }

    /**
     * Called on mounted
     */
    mounted(): void {
        this.onValueChanged();
        this.onParamTypeChanged();
    }

    /**
     * Converts value to string
     */
    @Watch("value")
    private onValueChanged(): void {
        if (this.value != undefined) {
            this.textValue = this.valueToString(this.value);
        } else {
            this.textValue = "";
        }
    }

    /**
     * Updates text value on param type change
     */
    @Watch("paramType")
    private onParamTypeChanged(): void {
        this.onTextValueChanged(this.textValue, this.textValue, true);
    }

    /**
     * Converts a value to a string
     */
    private valueToString(value: any) {
        if (this.paramType == "bool")  {
            return value ? "True" : "False";
        } else {
            return (value ?? "").toString();
        }
    }

    /**
     * Converts a string back to the value
     */
    private stringToValue(value: string): any {
        if (value != undefined) {
            if (this.paramType == "str") {
                return value;
            } else if (value != "") {
                switch(this.paramType) {
                    case "bool": {
                        return value == "True";
                    }
                    case "int": {
                        return Number.parseInt(value);
                    }
                    case "float": {
                        return Number.parseFloat(value);
                    }
                }
            } else {
                return null;
            }
        } else {
            return null;
        }
    }
}
</script>