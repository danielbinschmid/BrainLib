<template>
    <div>
        <v-card 
            v-for="property, idx in properties" :key="idx" 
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
                            v-model="property.name"
                        />
                    </v-flex>
                    <v-flex shrink class="mx-3 mt-4 d-flex flex-nowrap">
                        <v-btn
                            icon
                            @click="deleteProperty(idx)"
                            title="Delete"
                        >
                            <v-icon color="red"> mdi-delete </v-icon>
                        </v-btn>
                    </v-flex>
                </v-row>
                <v-select
                    v-model="property.type"
                    placeholder="type"
                    :items="typeNames"
                />
                <!--TODO: improved value UI -->
                <v-text-field
                    label="default value"
                    v-model="property.defaultValue"
                />
            </v-container>
        </v-card>
        <v-btn
            title="Add variable"
            icon
            large
            @click="addProperty"
        >
            <v-icon>
                mdi-plus
            </v-icon>
        </v-btn>
    </div>
</template>

<script lang="ts">
import { Component, Prop, Vue, Watch } from "vue-property-decorator";
import { ConfigType, ConfigVariables } from "@/data/AdapterData";

/**
 * Component which allows adding / removing config properties
 * Emits update:variables when variable change
 */
@Component({})
export default class ConfigPropertiesOption extends Vue {

    /**
     * Provided object with all ConfigVariables
     */
    @Prop()
    variables!: ConfigVariables

    /**
     * ConfigProperties based on variables
     */
    properties: ConfigProperty[] = [];

    /**
     * Watches variables deep and calculates properties based on it
     */
    @Watch("variables", {deep: true}) 
    variablesChanged(): void {
        const properties = [];
        for (const name in this.variables) {
            properties.push({
                name: name,
                type: this.variables[name].type,
                defaultValue: this.variables[name].defaultValue
            });
        }
        this.properties = properties;
    }

    /**
     * Watches properties deep, calculats variables based on it and emits
     */
    @Watch("properties", {deep: true}) 
    propertiesChanged(): void {
        const vars: ConfigVariables = {};
        for (const configProperty of this.properties) {
            vars[configProperty.name] = {
                type: configProperty.type,
                defaultValue: configProperty.defaultValue
            };
        }
        this.$emit("update:variables", vars);
    }

    /**
     * Called after component has been created, calls variablesChanged
     */
    created(): void {
        this.variablesChanged();
    }

    /**
     * Called to add a new config property
     */
    addProperty(): void {
        this.properties.push({
            name: "",
            type: ConfigType.STRING,
            defaultValue: ""
        });
    }

    /**
     * Called to delete the config property at the specified index
     * 
     * @param index: the index of the config property to delete
     */
    deleteProperty(index: number): void {
        this.properties.splice(index, 1)
    }

    /**
     * Gets a list of strings of all possible ConfigTypes
     */
    get typeNames(): string[] {
        return Object.values(ConfigType);
    }
}

/**
 * Interface which defines a 
 */
interface ConfigProperty {
    /**The name of the ConfigProperty */
    name: string,
    /**The type of the ConfigProperty */
    type: ConfigType, 
    /**The string-encoded defaultValue of the property, TODO: should be changed when value UI is available */
    defaultValue: string
}
</script>
<style>
.no-underline .v-text-field__details {
    display: none;
}
.no-underline {
    margin-top: 0 !important;
}
</style>