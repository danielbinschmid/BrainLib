<template>
    <div>
        <v-autocomplete
            v-if="formInput.type == 'autocomplete'"
            :items="formInput.items"
            dense
            filled
            clearable
            :rules="[rule]"
            v-model="formInput.model"
            :label="formInput.label"
            @change="$emit('currentValue', formInput)"
        ></v-autocomplete>
        <v-autocomplete
            v-if="formInput.type == 'autocomplete-chips'"
            :items="formInput.items"
            dense
            filled
            clearable
            chips
            multiple
            :rules="[rule]"
            v-model="formInput.model"
            :label="formInput.label"
            @change="$emit('currentValue', formInput)"
        ></v-autocomplete>
        <v-checkbox
            v-else-if="formInput.type == 'checkbox'"
            v-model="formInput.model"
            :label="formInput.label"
            :value="formInput.value"
            @change="$emit('currentValue', formInput)"
        ></v-checkbox>
        <template v-else-if="formInput.type == 'checkbox-group'">
            <v-row dense no-gutters>
                <v-col
                    class="shrink"
                    xl="3"
                    lg="4"
                    md="6"
                    sm="12"
                    xs="12"
                    align-self="center"
                    v-for="box in formInput.items"
                    :key="box"
                >
                    <v-checkbox
                        class="pa-0 ma-0"
                        v-model="formInput.model"
                        :label="`${box.toString()}`"
                        :value="`${box.toString()}`"
                        @change="$emit('currentValue', formInput)"
                    ></v-checkbox>
                </v-col>
            </v-row>
        </template>
        <v-text-field
            v-else-if="formInput.type == 'text'"
            v-model="formInput.model"
            filled
            :label="formInput.label"
            :rules="[rule]"
            clearable
            @change="$emit('currentValue', formInput)"
        ></v-text-field>
        <v-textarea
            v-else-if="formInput.type == 'textarea'"
            clearable
            filled
            :rules="[rule]"
            clear-icon="mdi-close-circle"
            :label="formInput.label"
        ></v-textarea>
        <v-radio-group
            v-else-if="formInput.type == 'radio'"
            v-model="formInput.model"
            @change="$emit('currentValue', formInput)"
        >
            <v-radio
                v-for="item in formInput.items"
                :key="item"
                :label="item"
                :value="item"
            ></v-radio>
        </v-radio-group>
        <v-slider
            v-else-if="formInput.type == 'slider'"
            v-model="formInput.model"
            :label="formInput.label"
            :thumb-size="24"
            thumb-label="always"
            :min="formInput.min"
            :max="formInput.max"
            @change="$emit('currentValue', formInput)"
        ></v-slider>
        <v-switch
            v-else-if="formInput.type == 'switch'"
            v-model="formInput.model"
            flat
            :label="formInput.label"
            @change="$emit('currentValue', formInput)"
        ></v-switch>
    </div>
</template>
<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import { Prop } from "vue-property-decorator";
import { IFormInput } from "../data/FormInput";

@Component({
    name: "InputRenderer",
})
export default class InputRenderer extends Vue {
    /**
     * Information regarding the form input,
     * depending on the type different inputs
     * like text, dropdown, slider ... are rendered.
     */
    @Prop({ type: Object })
    formInput!: IFormInput;

    rule(): string | boolean {
        if (typeof this.formInput.required != undefined) {
            if (this.formInput.required) {
                return this.formInput.model != "" || "This field is required";
            } else {
                return true;
            }
        } else {
            return true;
        }
    }
}
</script>