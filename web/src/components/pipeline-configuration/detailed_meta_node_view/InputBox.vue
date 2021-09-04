<template>
    <v-container>
        <!-- 
        List types    
        -->
        <div>
            <v-text-field
                :label="param_type"
                :value="value"
                :prefix="is_list ? list_prefix: ''"
                :suffix="is_list ? list_suffix: ''"
                filled
                v-model="text_field"
                :error="manual_error"
                dense
                :rules="is_list ? [rules.type_check]: [rules.required, rules.type_check]"
                prepend-icon="mdi-checkbox-blank-circle-outline"
            ></v-text-field>
        </div>
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import { mdiPowerOn } from '@mdi/js';
import {ConfigType } from '@/data/ConfigData'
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

    private is_list = false;

    private list_prefix = "[";
    private list_suffix = "]";

    private text_field = "";

    private manual_error = false;


    mounted(): void {
        if (this.param_type == ConfigType.INT_LIST || this.param_type == ConfigType.FLOAT_LIST || this.param_type == ConfigType.BOOL_LIST || this.param_type == ConfigType.STRING_LIST){
            this.is_list = true
        }

        if (this.value == undefined) {
            console.log("I am here");
            this.manual_error = true;
        } else{
            this.text_field = this.value;
        }
    }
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
                    const pattern = /^(T|F|true|false|True|False|0|1)$/
                    return pattern.test(value) || 'E.g. T for true, F for false' 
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
                    const pattern = /^((T|F|true|false|True|False|0|1)((\s)*,(\s)*(T|F|true|false|True|False|0|1))*)?$/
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
        if (this.manual_error) {
            this.manual_error = false;
        }
        if (this.rules.type_check(this.text_field) == true) {
            this.$emit("changed_value", this.text_field);
        }
    }
}
</script>