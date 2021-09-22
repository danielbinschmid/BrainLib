<template>
    <v-container>
        <!-- 
        List types    
        -->
        <div>
            <v-text-field v-if="paramType != stringType"
                :label="paramType"
                :disabled="freeze"
                :value="value"
                :prefix="isList ? listPrefix: ''"
                :suffix="isList ? listSuffix: ''"
                filled
                v-model="textField"
                :error="manualError"
                dense
                :rules="isList ? [rules.typeCheck]: [rules.required, rules.typeCheck]"
                prepend-icon="mdi-checkbox-blank-circle-outline"
            ></v-text-field>

            <v-text-field v-if="paramType == stringType"
                :label="paramType"
                :value="value"
                :disabled="freeze"
                prefix='"'
                suffix='"'
                filled
                v-model="textField"
                :error="manualError"
                dense
                :rules="isList ? [rules.typeCheck]: [rules.required, rules.typeCheck]"
                prepend-icon="mdi-checkbox-blank-circle-outline"
            ></v-text-field>
        </div>
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import {ConfigType } from '@/data/ConfigData'
@Component({
    name: "input-box",
    components:  {},
})

export default class InputBox extends Vue {
    @Prop()
    private paramType!: ConfigType;

    @Prop()
    private value!: string;

    @Prop()
    private otherValues!: string[];

    @Prop()
    private freeze!: boolean;
    
    private intList = ConfigType.INTLIST;
    private floatList = ConfigType.FLOATLIST;
    private stringList = ConfigType.STRINGLIST;
    private boolList = ConfigType.BOOLLIST;
    private intType = ConfigType.INT;
    private floatType = ConfigType.FLOAT
    private stringType = ConfigType.STRING;
    private boolType = ConfigType.BOOL;

    private isList = false;

    private listPrefix = "[";
    private listSuffix = "]";

    private textField = "";

    private manualError = false;


    mounted(): void {

        if (this.paramType == ConfigType.INTLIST || this.paramType == ConfigType.FLOATLIST || this.paramType == ConfigType.BOOLLIST || this.paramType == ConfigType.STRINGLIST){
            this.isList = true
        }

        if (this.value == undefined) {
            this.manualError = true;
        } else if (this.paramType == ConfigType.STRINGLIST) {
            let textFieldString = "";
            for (let stringElement of this.value){
                textFieldString = textFieldString + '"' + stringElement + '",';
            }
            if(textFieldString[textFieldString.length - 1] == ",") {
                this.textField = textFieldString.substring(0, textFieldString.length - 1);
            }else{
                this.textField = textFieldString;
            }
            
        }else{
            this.textField = this.value;
        }
    }
    private rules = {
          required: (value: string) => !!value || 'Required.',
          counter: (value: string)  => value.length <= 20 || 'Max 20 characters',
          typeCheck: (value: string)  => {
            switch(this.paramType) { 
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
                case ConfigType.INTLIST: { 
                    const pattern = /^((([+-]?)(([1-9])([0-9])*)|0)((\s)*,(\s)*(([+-]?)(([1-9])([0-9])*)|0))*)?$/
                    return pattern.test(value) || 'Invalid int list element.' 
                } 
                case ConfigType.FLOATLIST: { 
                    const pattern = /^((([+-]?)(([1-9])([0-9])*)|0)((\.([0-9])+)?)+((\s)*,(\s)*(([+-]?)(([1-9])([0-9])*)|0)((\.([0-9])+)?)+)*)?$/
                    return pattern.test(value) || 'Invalid float list element. E.g. 0.1' 
                } 
                case ConfigType.STRINGLIST: { 
                    const pattern = /^(("([^"])*")((\s)*,(\s)*("([^"])*"))*)?$/
                    return pattern.test(value) || 'Invalid string list element. Use only unicode characters' 
                } 
                case ConfigType.BOOLLIST: { 
                    const pattern = /^((T|F|true|false|True|False|0|1)((\s)*,(\s)*(T|F|true|false|True|False|0|1))*)?$/
                    return pattern.test(value) || 'Invalid boolean list element. T for true, F for false.' 
                } 
                default: { 
                    return true;
                } 
            }
          },
    }

    parseBool(boolString: string): boolean {
        if (boolString == "T" || boolString == "true" || boolString == "True" || boolString == "1") {
            return true;
        }else if(boolString == "F" || boolString == "false" || boolString == "False" || boolString == "0"){
            return false;
        }else {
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
                    stringList.push(stringElement.substring(charStart + 1, i));
                    readingString = false;
                }
            }
        }
        return stringList;
    }


    @Watch("textField")
    logTextField(): void {
        if (this.manualError) {
            this.manualError = false;
        }
        if (this.rules.typeCheck(this.textField) == true) {
            let emitValue: any;
            switch(this.paramType) { 
                case ConfigType.INT: { 
                    emitValue = parseInt(this.textField);
                    break;
                }
                case ConfigType.FLOAT: {
                    emitValue = parseFloat(this.textField);
                    break;
                }
                case ConfigType.BOOL: {
                    emitValue = this.parseBool(this.textField);
                    break;
                }
                case ConfigType.STRING: {
                    emitValue = this.textField;
                    break;
                }
                case ConfigType.INTLIST: {
                    if (typeof this.textField == "string"){
                        let stringList = this.textField.split(',');
                        let intList: number[] = [];
                        for (let stringListElement of stringList) {
                            intList.push(parseInt(stringListElement));
                        }
                        emitValue = intList;
                    }else{
                        emitValue = this.textField;
                    }
                    break;
                }
                case ConfigType.FLOATLIST: {
                    if (typeof this.textField == "string"){ 
                        let stringList = this.textField.split(',');
                        let floatList: number[] = [];
                        for (let stringListElement of stringList) {
                            floatList.push(parseFloat(stringListElement));
                        }
                        emitValue = floatList;
                    }else{
                        emitValue = this.textField;
                    }
                    
                    break;
                }
                case ConfigType.BOOLLIST: {
                    if (typeof this.textField == "string") {
                        let stringList = this.textField.split(',');
                        let boolList: boolean[] = [];
                        for (let stringListElement of stringList) {
                            boolList.push(this.parseBool(stringListElement));
                        }
                        emitValue = boolList;
                    }else{
                        emitValue = this.textField;
                    }
                    
                    break;
                }
                case ConfigType.STRINGLIST: {
                    emitValue = this.parseStringList(this.textField);
                    break;
                }
                default: {
                    console.log("error in converting string to intended type")
                    break;
                }
            }

            if (!this.freeze) {
                this.$emit("changedValue", emitValue); 
            }
            
        }
    }
}
</script>