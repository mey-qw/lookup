package main

import (
	"encoding/json"
	"fmt"
	"io/ioutil"
	"os"
	"path/filepath"
	"regexp"
	"strings"

	"github.com/bwmarrin/discordgo"
)

var (
	Token           = os.Getenv("")
	DumpDirectories = []string{"dump"}
	resultsCache    = make(map[string]map[string]string)
)

func main() {
	if Token == "" {
		fmt.Println("Bot token is not set. Please set the DISCORD_BOT_TOKEN environment variable.")
		return
	}

	fmt.Println("MTI4MDAwNjE1Mzc2NTM4ODM5MQ.GgUvSZ.0F4kTUVNxWBwIA43-ke7kNrV24Pc-r7vEFDS9w", Token) // Debug: Print token to verify

	dg, err := discordgo.New("Bot " + Token)
	if err != nil {
		fmt.Println("Error creating Discord session,", err)
		return
	}

	dg.AddHandler(onReady)
	dg.AddHandler(onMessageCreate)
	dg.AddHandler(onInteractionCreate)
	dg.Identify.Intents = discordgo.IntentsGuildMessages

	err = dg.Open()
	if err != nil {
		fmt.Println("Error opening connection,", err)
		return
	}

	fmt.Println("Bot is now running. Press CTRL+C to exit.")
	select {}
}

func onReady(s *discordgo.Session, event *discordgo.Ready) {
	fmt.Printf("Connected as %v\n", s.State.User)
	loadResults()
}

func loadResults() {
	resultsCache = make(map[string]map[string]string)

	for _, dumpDirectory := range DumpDirectories {
		files, err := ioutil.ReadDir(dumpDirectory)
		if err != nil {
			fmt.Println("Error reading directory:", err)
			continue
		}

		for _, file := range files {
			filePath := filepath.Join(dumpDirectory, file.Name())
			if file.IsDir() {
				continue
			}

			data, err := ioutil.ReadFile(filePath)
			if err != nil {
				fmt.Println("Error reading file:", err)
				continue
			}

			lines := strings.Split(string(data), "\n")
			for _, line := range lines {
				if line == "" {
					continue
				}

				var record map[string]interface{}
				err = json.Unmarshal([]byte(line), &record)
				if err != nil {
					continue
				}

				identifiers, ok := record["identifiers"].([]interface{})
				if ok {
					for _, id := range identifiers {
						idStr := fmt.Sprintf("%v", id)
						resultsCache[idStr] = make(map[string]string)
						resultsCache[idStr]["source_file"] = fmt.Sprintf("%v", record["source_file"])
						resultsCache[idStr]["name"] = fmt.Sprintf("%v", record["name"])
					}
				}
			}
		}
	}
}

func onMessageCreate(s *discordgo.Session, m *discordgo.MessageCreate) {
	if !strings.HasPrefix(m.Content, "+lookup ") {
		return
	}

	args := strings.Fields(m.Content)
	if len(args) < 2 {
		s.ChannelMessageSend(m.ChannelID, "Please provide a Discord ID.")
		return
	}

	discordID := args[1]
	if !regexp.MustCompile(`^\d{17,19}$`).MatchString(discordID) {
		s.ChannelMessageSend(m.ChannelID, "The ID must be a valid Discord ID.")
		return
	}

	user, err := s.User(discordID)
	if err != nil {
		s.ChannelMessageSend(m.ChannelID, "User not found.")
		return
	}

	data := lookupData(discordID)
	if data == nil {
		embed := &discordgo.MessageEmbed{
			Title: "Title here",
			Color: 0x0008ff,
			Footer: &discordgo.MessageEmbedFooter{
				Text: "Some footer text",
			},
		}
		s.ChannelMessageSendEmbed(m.ChannelID, embed)
		return
	}

	embed := createEmbed(data, user, discordID)
	buttons := []discordgo.MessageComponent{
		discordgo.ActionsRow{
			Components: []discordgo.MessageComponent{
				discordgo.Button{
					Label:    "Send to DM",
					Style:    discordgo.PrimaryButton,
					CustomID: "send_dm_" + discordID,
				},
				discordgo.Button{
					Label:    "Delete Embed",
					Style:    discordgo.DangerButton,
					CustomID: "delete_embed_" + discordID,
				},
			},
		},
	}

	msg, err := s.ChannelMessageSendComplex(m.ChannelID, &discordgo.MessageSend{
		Embed:      embed,
		Components: buttons,
	})
	if err != nil {
		fmt.Println("Error sending message:", err)
		return
	}

	resultsCache[discordID]["message_id"] = msg.ID
	resultsCache[discordID]["channel_id"] = m.ChannelID
}

func lookupData(discordID string) map[string]string {
	identifier := "discord:" + discordID
	data, exists := resultsCache[identifier]
	if !exists {
		return nil
	}

	return map[string]string{
		"Server Name":       strings.TrimSuffix(filepath.Base(data["source_file"]), filepath.Ext(data["source_file"])),
		"Name":              data["name"],
		"Discord ID":        discordID,
		"Steam ID":          extractIdentifier(identifier, "steam:"),
		"Xbox Live ID":      extractIdentifier(identifier, "xbl:"),
		"Microsoft Live ID": extractIdentifier(identifier, "live:"),
		"FiveM ID":          extractIdentifier(identifier, "fivem:"),
		"License ID":        extractIdentifier(identifier, "license:"),
		"License 2 ID":      extractIdentifier(identifier, "license2:"),
	}
}

func extractIdentifier(identifier, prefix string) string {
	ids, ok := resultsCache[identifier]["identifiers"]
	if !ok {
		return "?"
	}

	for _, id := range strings.Split(ids, ",") {
		idStr := strings.TrimSpace(id)
		if strings.HasPrefix(idStr, prefix) {
			return strings.TrimPrefix(idStr, prefix)
		}
	}

	return "?"
}

func createEmbed(data map[string]string, user *discordgo.User, discordID string) *discordgo.MessageEmbed {
	return &discordgo.MessageEmbed{
		Title: fmt.Sprintf("🔎 Information for %s (%s)", user.Username, discordID),
		Color: 0x0008ff,
		Fields: []*discordgo.MessageEmbedField{
			{
				Name:   "📌 Server Name",
				Value:  data["Server Name"],
				Inline: false,
			},
			{
				Name:   "📋 Name",
				Value:  fmt.Sprintf("`%v`", data["Name"]),
				Inline: false,
			},
			{
				Name:   "Discord ID",
				Value:  fmt.Sprintf("`%v`", data["Discord ID"]),
				Inline: false,
			},
			{
				Name:   "Steam ID",
				Value:  fmt.Sprintf("`%v`", data["Steam ID"]),
				Inline: false,
			},
			{
				Name:   "Xbox Live ID",
				Value:  fmt.Sprintf("`%v`", data["Xbox Live ID"]),
				Inline: false,
			},
			{
				Name:   "Microsoft Live ID",
				Value:  fmt.Sprintf("`%v`", data["Microsoft Live ID"]),
				Inline: false,
			},
			{
				Name:   "FiveM ID",
				Value:  fmt.Sprintf("`%v`", data["FiveM ID"]),
				Inline: false,
			},
			{
				Name:   "🔗 License ID",
				Value:  fmt.Sprintf("`%v`", data["License ID"]),
				Inline: false,
			},
			{
				Name:   "🔗 License 2 ID",
				Value:  fmt.Sprintf("`%v`", data["License 2 ID"]),
				Inline: false,
			},
		},
		Footer: &discordgo.MessageEmbedFooter{
			Text: "Page: 1/1 | .gg/rleak",
		},
		Thumbnail: &discordgo.MessageEmbedThumbnail{
			URL: user.AvatarURL(""),
		},
	}
}

func onInteractionCreate(s *discordgo.Session, i *discordgo.InteractionCreate) {
	if i.Type != discordgo.InteractionMessageComponent {
		return
	}

	data := i.MessageComponentData().CustomID
	discordID := strings.TrimPrefix(data, "send_dm_")
	if strings.HasPrefix(data, "send_dm_") {
		handleSendDM(s, i, discordID)
	} else if strings.HasPrefix(data, "delete_embed_") {
		handleDeleteEmbed(s, i, discordID)
	}
}

func handleSendDM(s *discordgo.Session, i *discordgo.InteractionCreate, discordID string) {
	user, err := s.User(discordID)
	if err != nil {
		s.InteractionRespond(i.Interaction, &discordgo.InteractionResponse{
			Type: discordgo.InteractionResponseChannelMessageWithSource,
			Data: &discordgo.InteractionResponseData{
				Content: "User not found.",
			},
		})
		return
	}

	data := lookupData(discordID)
	if data == nil {
		s.InteractionRespond(i.Interaction, &discordgo.InteractionResponse{
			Type: discordgo.InteractionResponseChannelMessageWithSource,
			Data: &discordgo.InteractionResponseData{
				Content: "No data found to send.",
			},
		})
		return
	}

	embed := createEmbed(data, user, discordID)
	channel, err := s.UserChannelCreate(discordID)
	if err != nil {
		s.InteractionRespond(i.Interaction, &discordgo.InteractionResponse{
			Type: discordgo.InteractionResponseChannelMessageWithSource,
			Data: &discordgo.InteractionResponseData{
				Content: "Failed to send DM.",
			},
		})
		return
	}

	_, err = s.ChannelMessageSendEmbed(channel.ID, embed)
	if err != nil {
		s.InteractionRespond(i.Interaction, &discordgo.InteractionResponse{
			Type: discordgo.InteractionResponseChannelMessageWithSource,
			Data: &discordgo.InteractionResponseData{
				Content: "Failed to send DM.",
			},
		})
		return
	}

	s.InteractionRespond(i.Interaction, &discordgo.InteractionResponse{
		Type: discordgo.InteractionResponseChannelMessageWithSource,
		Data: &discordgo.InteractionResponseData{
			Content: "Data has been sent to your DM.",
		},
	})
}

func handleDeleteEmbed(s *discordgo.Session, i *discordgo.InteractionCreate, discordID string) {
	messageID := resultsCache[discordID]["message_id"]
	channelID := resultsCache[discordID]["channel_id"]

	err := s.ChannelMessageDelete(channelID, messageID)
	if err != nil {
		s.InteractionRespond(i.Interaction, &discordgo.InteractionResponse{
			Type: discordgo.InteractionResponseChannelMessageWithSource,
			Data: &discordgo.InteractionResponseData{
				Content: "Failed to delete the message.",
			},
		})
		return
	}

	s.InteractionRespond(i.Interaction, &discordgo.InteractionResponse{
		Type: discordgo.InteractionResponseChannelMessageWithSource,
		Data: &discordgo.InteractionResponseData{
			Content: "Embed deleted successfully.",
		},
	})
}
