<template>
    <div>
        <v-card 
            v-for="variable, idx in variables" :key="idx" 
            class="mb-3 mx-3"
        >
            <v-container>
                <v-row>
                    <v-flex
                        grow
                        class="mx-3 d-flex flex-nowrap"
                        style="max-width: calc(100% - 85px)"
                    >
                        <v-text-field
                            label="name"
                            requiered
                            v-model="variable.identifier"
                        />
                    </v-flex>
                    <v-flex shrink class="mx-3 mt-4 d-flex flex-nowrap">
                        <v-tooltip bottom>
                            <template v-slot:activator="{ on, attrs }">
                                <v-btn
                                    icon
                                    color="error"
                                    @click="deleteVariable(idx)"
                                    v-bind="attrs"
                                    v-on="on"
                                >
                                    <v-icon>
                                        mdi-close-thick
                                    </v-icon>
                                </v-btn>
                            </template>
                            <span>Delete</span>
                        </v-tooltip>
                    </v-flex>
                </v-row>
                <v-select
                    v-model="variable.type"
                    placeholder="type"
                    :items="typeNames"
                />
                <input-box
                    :paramType="variable.type"
                    v-model="variable.defaultValue"
                    class="input-box"
                />
            </v-container>
        </v-card>
        <div class="center-container">
            <v-tooltip bottom>
                <template v-slot:activator="{ on, attrs }">
                    <v-btn
                        icon
                        @click="addVariable"
                        v-bind="attrs"
                        v-on="on"
                    >
                        <v-icon>
                            mdi-plus
                        </v-icon>
                    </v-btn>
                </template>
                <span>Add variable</span>
            </v-tooltip>
        </div>
    </div>
</template>

<script lang="ts">
import { Component, Prop, Vue, Watch } from "vue-property-decorator";
import * as api from "@/data/api" ;
import InputBox from "@/components/input-box/InputBox.vue";

/**
 * Component which allows adding / removing config properties
 * Emits update:variables when variable change
 */
@Component({
    components: {
        InputBox
    }
})
export default class ConfigPropertiesOption extends Vue {

    /**
     * Provided object with all ConfigVariables
     */
    @Prop()
    variables!: api.ConfigParam[]

    /**
     * Watches variables deep and calculates properties based on it
     */
    @Watch("variables", {deep: true}) 
    variablesChanged(): void {
        this.$emit("update:variables", this.variables?.map(variable => ({
            identifier: variable.identifier,
            type: variable.type,
            defaultValue: variable.defaultValue
        })) ?? null);
    }

    /**
     * Called after component has been mounted, calls variablesChanged
     */
    mounted(): void {
        this.variablesChanged();
    }

    /**
     * Called to add a new config property
     */
    addVariable(): void {
        this.variables.push({
            identifier: "",
            type: "str",
            defaultValue: null as any
        });
    }

    /**
     * Called to delete the config property at the specified index
     * 
     * @param index: the index of the config property to delete
     */
    deleteVariable(index: number): void {
        this.variables.splice(index, 1)
    }

    /**
     * Gets a list of strings of all possible ConfigTypes
     */
    typeNames: string[] = ["str", "int", "float", "bool", "List[str]", "List[int]", "List[float]", "List[bool]"]
}

</script>
<style>
.input-box .v-input .v-text-field__details,
.no-underline .v-text-field__details {
    display: none;
}

.input-box .v-input,
.no-underline {
    margin-top: 0 !important;
}
.center-container {
    display: flex;
    justify-content: center;
}
</style>