<template>
    <v-container>
        <!-- 
        List types    
        -->
        <div v-if="param_type == int_list">
            <v-text-field
                :label="param_type"
                :value="value"
                filled
                dense
                prepend-icon="mdi-checkbox-blank-circle-outline"
                :rules="[rules.required, rules.type_check]"
                :prefix="list_prefix"
                :suffix="list_suffix"
            ></v-text-field>
        </div>
        <div v-if="param_type == float_list">
            <v-text-field
                :label="param_type"
                :value="value"
                filled
                dense
                prepend-icon="mdi-checkbox-blank-circle-outline"
                :rules="[rules.required, rules.type_check]"
                :prefix="list_prefix"
                :suffix="list_suffix"
            ></v-text-field>
        </div>
        <div v-if="param_type == string_list">
            <v-text-field
                :label="param_type"
                :value="value"
                filled
                dense
                prepend-icon="mdi-checkbox-blank-circle-outline"
                :rules="[rules.required, rules.type_check]"
                :prefix="list_prefix"
                :suffix="list_suffix"
            ></v-text-field>
        </div>
        <div v-if="param_type == bool_list">
            <v-text-field
                :label="param_type"
                :value="value"
                filled
                dense
                prepend-icon="mdi-checkbox-blank-circle-outline"
                :rules="[rules.required, rules.type_check]"
                :prefix="list_prefix"
                :suffix="list_suffix"
            ></v-text-field>
        </div>

        <!-- 
        single value types   
        -->
        <div v-if="param_type == int_type">
            <v-text-field
                :label="param_type"
                :value="value"
                v-model="text_field"
                filled
                dense
                prepend-icon="mdi-checkbox-blank-circle-outline"
                :rules="[rules.required, rules.type_check]"
            ></v-text-field>
        </div>
        <div v-if="param_type == float_type">
            <v-text-field
                :label="param_type"
                :value="value"
                filled
                dense
                :rules="[rules.required, rules.type_check]"
                prepend-icon="mdi-checkbox-blank-circle-outline"
            ></v-text-field>
        </div>
        <div v-if="param_type == string_type">
            <v-text-field
                :label="param_type"
                :value="value"
                filled
                dense
                :rules="[rules.required, rules.type_check]"
                prepend-icon="mdi-checkbox-blank-circle-outline"
            ></v-text-field>
        </div>
        <div v-if="param_type == bool_type">
            <v-text-field
                :label="param_type"
                :value="value"
                filled
                dense
                :rules="[rules.required, rules.type_check]"
                prepend-icon="mdi-checkbox-blank-circle-outline"
            ></v-text-field>
        </div>
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import { mdiPowerOn } from '@mdi/js';
import {ConfigType } from '@/data/AdapterData'
@Component({
    name: "input-box",
    components:  {},
})

export default class InputBox extends Vue {
    @Prop()
    private param_type!: ConfigType;

    @Prop()
    private value!: string;

    @Prop()
    private other_values!: string[];
    
    private int_list = ConfigType.INT_LIST;
    private float_list = ConfigType.FLOAT_LIST;
    private string_list = ConfigType.STRING_LIST;
    private bool_list = ConfigType.BOOL_LIST;
    private int_type = ConfigType.INT;
    private float_type = ConfigType.FLOAT
    private string_type = ConfigType.STRING;
    private bool_type = ConfigType.BOOL;

    private list_prefix = "[";
    private list_suffix = "]";

    private text_field = this.value;
    private rules = {
          required: (value: string) => !!value || 'Required.',
          counter: (value: string)  => value.length <= 20 || 'Max 20 characters',
          type_check: (value: string)  => {
            switch(this.param_type) { 
                case ConfigType.INT: { 
                    const pattern = /^(([+-]?)(([1-9])([0-9])*)|0)$/
                    return pattern.test(value) || 'Invalid int. Use only numbers' 
                } 
                case ConfigType.FLOAT: { 
                    const pattern = /^(([+-]?)(([1-9])([0-9])*)|0)\.([0-9])+$/
                    return pattern.test(value) || 'Invalid int. Use only floating point values. E.g. 0.1' 
                } 
                case ConfigType.STRING: { 
                    const pattern = /^([^])*$/
                    return pattern.test(value) || 'Invalid string. Use only unicode characters' 
                } 
                case ConfigType.BOOL: { 
                    const pattern = /^(T|F)$/
                    return pattern.test(value) || 'Use T for true and F for false' 
                } 
                // (a((\s)*\,(\s)*a)*)?
                case ConfigType.INT_LIST: { 
                    const pattern = /^((([+-]?)(([1-9])([0-9])*)|0)((\s)*,(\s)*(([+-]?)(([1-9])([0-9])*)|0))*)?$/
                    return pattern.test(value) || 'Invalid int list element.' 
                } 
                case ConfigType.FLOAT_LIST: { 
                    const pattern = /^((([+-]?)(([1-9])([0-9])*)|0)\.([0-9])+((\s)*,(\s)*(([+-]?)(([1-9])([0-9])*)|0)\.([0-9])+)*)?$/
                    return pattern.test(value) || 'Invalid float list element. E.g. 0.1' 
                } 
                case ConfigType.STRING_LIST: { 
                    const pattern = /^([^])*?$/
                    return pattern.test(value) || 'Invalid string list element. Use only unicode characters' 
                } 
                case ConfigType.BOOL_LIST: { 
                    const pattern = /^((T|F)((\s)*,(\s)*(T|F))*)?$/
                    return pattern.test(value) || 'Invalid boolean list element. T for true, F for false.' 
                } 
                default: { 
                    return true;
                } 
            }
          },
    }

    @Watch("text_field")
    log_text_field(): void {
        if (this.rules.type_check(this.text_field) == true) {
            this.$emit("changed_value", this.text_field);
        }
    }
}
</script>