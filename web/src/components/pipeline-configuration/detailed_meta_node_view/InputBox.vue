<template>
    <v-container>
        <!-- 
        List types    
        -->
        <div>
            <v-text-field v-if="param_type != string_type"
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

            <v-text-field v-if="param_type == string_type"
                :label="param_type"
                :value="value"
                prefix='"'
                suffix='"'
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

    @Prop()
    private freeze!: boolean;
    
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
        } else if (this.param_type == ConfigType.STRING_LIST) {
            let textFieldString = "";
            for (let stringElement of this.value){
                textFieldString = textFieldString + '"' + stringElement + '",';
            }
            if(textFieldString[textFieldString.length - 1] == ",") {
                this.text_field = textFieldString.substring(0, textFieldString.length - 1);
            }else{
                this.text_field = textFieldString;
            }
            
        }else{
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
                    const pattern = /^(([+-]?)(([1-9])([0-9])*)|0)((\.([0-9])+)?)+$/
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
                    const pattern = /^((([+-]?)(([1-9])([0-9])*)|0)((\.([0-9])+)?)+((\s)*,(\s)*(([+-]?)(([1-9])([0-9])*)|0)((\.([0-9])+)?)+)*)?$/
                    return pattern.test(value) || 'Invalid float list element. E.g. 0.1' 
                } 
                case ConfigType.STRING_LIST: { 
                    const pattern = /^(("([^"])*")((\s)*,(\s)*("([^"])*"))*)?$/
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

    parseBool(bool_string: string): boolean {
        if (bool_string == "T" || bool_string == "true" || bool_string == "True" || bool_string == "1") {
            return true;
        }else if(bool_string == "F" || bool_string == "false" || bool_string == "False" || bool_string == "0"){
            return false;
        }else {
            console.log("can not convert string to bool");
            return true;
        }
    }


    parseStringList(stringElement: string): string[] {
        let stringList: string[] = [];
        var charStart = 0;
        let readingString = false;
        for (var i = 0; i < stringElement.length; i++) {
            if (!readingString) {
                if (stringElement[i] == '"'){
                    charStart = i;
                    readingString = true;
                }
            }else {
                if(stringElement[i] == '"') {
                    console.log("pushed " + stringElement.substring(charStart + 1, i))
                    stringList.push(stringElement.substring(charStart + 1, i))
                    readingString = false;
                }
            }
        }
        return stringList;
    }


    @Watch("text_field")
    log_text_field(): void {
        console.log("type")
        console.log(typeof this.text_field)
        if (this.manual_error) {
            this.manual_error = false;
        }
        if (this.rules.type_check(this.text_field) == true) {
            let emit_value: any;
            switch(this.param_type) { 
                case ConfigType.INT: { 
                    emit_value = parseInt(this.text_field);
                    break;
                }
                case ConfigType.FLOAT: {
                    emit_value = parseFloat(this.text_field);
                    break;
                }
                case ConfigType.BOOL: {
                    emit_value = this.parseBool(this.text_field);
                    break;
                }
                case ConfigType.STRING: {
                    emit_value = this.text_field;
                    break;
                }
                case ConfigType.INT_LIST: {
                    if (typeof this.text_field == "string"){
                        let stringList = this.text_field.split(',');
                        let intList: number[] = [];
                        for (let stringListElement of stringList) {
                            intList.push(parseInt(stringListElement));
                        }
                        emit_value = intList;
                    }else{
                        emit_value = this.text_field;
                    }
                    break;
                }
                case ConfigType.FLOAT_LIST: {
                    if (typeof this.text_field == "string"){ 
                        let stringList = this.text_field.split(',');
                        let floatList: number[] = [];
                        for (let stringListElement of stringList) {
                            floatList.push(parseFloat(stringListElement));
                        }
                        emit_value = floatList;
                    }else{
                        emit_value = this.text_field;
                    }
                    
                    break;
                }
                case ConfigType.BOOL_LIST: {
                    if (typeof this.text_field == "string") {
                        let stringList = this.text_field.split(',');
                        let boolList: boolean[] = [];
                        for (let stringListElement of stringList) {
                            boolList.push(this.parseBool(stringListElement));
                        }
                        emit_value = boolList;
                    }else{
                        emit_value = this.text_field;
                    }
                    
                    break;
                }
                case ConfigType.STRING_LIST: {
                    emit_value = this.parseStringList(this.text_field);
                    break;
                }
                default: {
                    console.log("error in converting string to intended type")
                    break;
                }
            }

            if (!this.freeze) {
                this.$emit("changed_value", emit_value); 
            }
            
        }
    }
}
</script>